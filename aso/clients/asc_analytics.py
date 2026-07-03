"""Read and initialize App Store Connect analytics report data.

ASC analytics reports are exposed as report requests -> reports -> instances ->
segments, where each segment points to a downloadable CSV/TSV payload.
"""

from __future__ import annotations

import csv
import gzip
import io
import re
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Iterable

import requests

from aso.clients.asc_read import ASCReadClient, BASE
from aso.config import AppConfig


class ASCAnalyticsClient(ASCReadClient):
    """ASC client for App Analytics reports.

    Uses the Sales and Reports scoped key when configured, while keeping the
    metadata read/write clients on their existing credentials.
    """

    @classmethod
    def for_app(cls, app: AppConfig) -> "ASCAnalyticsClient":
        issuer_id, key_id, private_key = app.secrets.asc_analytics_credentials()
        return cls(issuer_id, key_id, private_key)

    def post(self, path: str, payload: dict) -> dict:
        url = path if path.startswith("http") else f"{BASE}{'' if path.startswith('/') else '/'}{path}"
        r = requests.post(
            url,
            json=payload,
            headers={
                "Authorization": f"Bearer {self._token()}",
                "Content-Type": "application/json",
            },
            timeout=30,
        )
        if r.status_code >= 400:
            raise RuntimeError(f"POST {url} -> {r.status_code}\n{r.text}")
        return r.json()

    def create_analytics_report_request(self, app_id: str, access_type: str = "ONGOING") -> dict:
        payload = {
            "data": {
                "type": "analyticsReportRequests",
                "attributes": {
                    "accessType": access_type,
                },
                "relationships": {
                    "app": {
                        "data": {
                            "type": "apps",
                            "id": app_id,
                        }
                    }
                },
            }
        }
        return self.post("/analyticsReportRequests", payload)


@dataclass
class ASCAnalyticsSnapshot:
    captured_on: str
    window_days: int
    metrics: dict[str, float | int | None] = field(default_factory=dict)
    reports_used: list[str] = field(default_factory=list)
    source_notes: list[str] = field(default_factory=list)
    source_errors: list[str] = field(default_factory=list)

    def as_json(self) -> dict:
        return {
            "captured_on": self.captured_on,
            "window_days": self.window_days,
            "metrics": self.metrics,
            "reports_used": self.reports_used,
            "source_notes": self.source_notes,
            "source_errors": self.source_errors,
        }


def collect_asc_analytics_snapshot(
    client: ASCReadClient,
    app_id: str,
    *,
    window_days: int = 14,
    max_segments: int = 30,
    ensure_report_request: bool = False,
    report_request_access_type: str = "ONGOING",
) -> ASCAnalyticsSnapshot:
    errors: list[str] = []
    notes: list[str] = []
    reports_used: list[str] = []
    all_rows: list[dict[str, str]] = []

    try:
        requests_data = client.analytics_report_requests(app_id).get("data", [])
    except Exception as e:
        return ASCAnalyticsSnapshot(
            captured_on=date.today().isoformat(),
            window_days=window_days,
            metrics=_empty_metrics(),
            source_notes=notes,
            source_errors=[f"analytics report requests unavailable: {e}"],
        )

    if not requests_data and ensure_report_request and hasattr(client, "create_analytics_report_request"):
        try:
            created = client.create_analytics_report_request(  # type: ignore[attr-defined]
                app_id, access_type=report_request_access_type
            )
            created_data = created.get("data")
            if created_data:
                requests_data = [created_data]
            notes.append("analytics report request created; report files may become available later")
        except Exception as e:
            errors.append(f"analytics report request creation failed: {e}")

    if not requests_data:
        return ASCAnalyticsSnapshot(
            captured_on=date.today().isoformat(),
            window_days=window_days,
            metrics=_empty_metrics(),
            source_notes=notes,
            source_errors=errors + ["no analytics report requests found for app"],
        )

    cutoff = date.today() - timedelta(days=window_days)
    downloaded = 0
    for request in requests_data:
        request_id = request.get("id")
        if not request_id:
            continue
        try:
            reports = client.analytics_reports(request_id).get("data", [])
        except Exception as e:
            errors.append(f"reports unavailable for request {request_id}: {e}")
            continue
        for report in reports:
            report_id = report.get("id")
            report_name = (report.get("attributes") or {}).get("name") or report_id or "unknown"
            if not report_id or not _looks_relevant_report(report_name):
                continue
            try:
                instances = client.analytics_report_instances(report_id).get("data", [])
            except Exception as e:
                errors.append(f"instances unavailable for report {report_name}: {e}")
                continue
            for instance in instances:
                instance_id = instance.get("id")
                if not instance_id or not _instance_in_window(instance, cutoff):
                    continue
                try:
                    segments = client.analytics_report_segments(instance_id).get("data", [])
                except Exception as e:
                    errors.append(f"segments unavailable for report {report_name}: {e}")
                    continue
                for segment in segments:
                    url = ((segment.get("attributes") or {}).get("url") or "").strip()
                    if not url:
                        continue
                    try:
                        all_rows.extend(read_report_rows(download_report_segment(url)))
                        reports_used.append(report_name)
                    except Exception as e:
                        errors.append(f"download failed for report {report_name}: {e}")
                    downloaded += 1
                    if downloaded >= max_segments:
                        break
                if downloaded >= max_segments:
                    break
            if downloaded >= max_segments:
                break
        if downloaded >= max_segments:
            break

    return ASCAnalyticsSnapshot(
        captured_on=date.today().isoformat(),
        window_days=window_days,
        metrics=aggregate_metrics(all_rows),
        reports_used=sorted(set(reports_used)),
        source_notes=notes,
        source_errors=errors,
    )


def download_report_segment(url: str) -> bytes:
    response = requests.get(url, timeout=60)
    if response.status_code >= 400:
        raise RuntimeError(f"GET segment -> {response.status_code}: {response.text[:200]}")
    return response.content


def read_report_rows(payload: bytes) -> list[dict[str, str]]:
    if payload[:2] == b"\x1f\x8b":
        payload = gzip.decompress(payload)
    text = payload.decode("utf-8-sig", errors="replace")
    sample = text[:4096]
    delimiter = "\t" if sample.count("\t") > sample.count(",") else ","
    return list(csv.DictReader(io.StringIO(text), delimiter=delimiter))


def aggregate_metrics(rows: Iterable[dict[str, str]]) -> dict[str, float | int | None]:
    totals = {
        "impressions": 0.0,
        "product_page_views": 0.0,
        "first_time_downloads": 0.0,
        "redownloads": 0.0,
        "updates": 0.0,
        "downloads": 0.0,
        "installs": 0.0,
        "proceeds_usd": 0.0,
        "paying_users": 0.0,
        "in_app_purchases": 0.0,
    }
    found = {key: False for key in totals}

    for row in rows:
        normalized = {_normalize_header(k): v for k, v in row.items() if k}
        counts = _first_number(normalized, {"counts", "count"})
        purchases = _first_number(normalized, {"purchases", "purchase"})

        event = _norm_value(normalized.get("event"))
        if counts is not None and event == "impression":
            _add_metric(totals, found, "impressions", counts)
        elif counts is not None and event == "pageview":
            _add_metric(totals, found, "product_page_views", counts)

        download_type = _norm_value(normalized.get("downloadtype"))
        if counts is not None and download_type:
            if download_type == "firsttimedownload":
                _add_metric(totals, found, "first_time_downloads", counts)
                _add_metric(totals, found, "downloads", counts)
            elif download_type == "redownload":
                _add_metric(totals, found, "redownloads", counts)
            elif download_type in {"manualupdate", "autoupdate"}:
                _add_metric(totals, found, "updates", counts)

        purchase_type = _norm_value(normalized.get("purchasetype"))
        if purchases is not None and purchase_type == "inapppurchases":
            _add_metric(totals, found, "in_app_purchases", purchases)

        proceeds = _first_number(normalized, {"proceedsinusd", "proceedsusd", "proceeds"})
        if proceeds is not None:
            _add_metric(totals, found, "proceeds_usd", proceeds)

        paying_users = _first_number(normalized, {"payingusers", "payinguser"})
        if paying_users is not None:
            # Apple warns this field is not summable across rows. Keeping max
            # avoids double-counting the same user across dimensions.
            totals["paying_users"] = max(totals["paying_users"], paying_users)
            found["paying_users"] = True

        for metric, candidates in _METRIC_COLUMNS.items():
            value = _first_number(normalized, candidates)
            if value is not None:
                _add_metric(totals, found, metric, value)
                if metric == "first_time_downloads":
                    _add_metric(totals, found, "downloads", value)

    product_page_views = totals["product_page_views"] if found["product_page_views"] else None
    downloads = totals["downloads"] if found["downloads"] else None
    conversion = None
    if product_page_views and downloads is not None:
        conversion = downloads / product_page_views

    return {
        "impressions": int(totals["impressions"]) if found["impressions"] else None,
        "product_page_views": int(totals["product_page_views"]) if found["product_page_views"] else None,
        "first_time_downloads": int(totals["first_time_downloads"]) if found["first_time_downloads"] else None,
        "redownloads": int(totals["redownloads"]) if found["redownloads"] else None,
        "updates": int(totals["updates"]) if found["updates"] else None,
        "downloads": int(totals["downloads"]) if found["downloads"] else None,
        "installs": int(totals["installs"]) if found["installs"] else None,
        "proceeds_usd": totals["proceeds_usd"] if found["proceeds_usd"] else None,
        "paying_users": int(totals["paying_users"]) if found["paying_users"] else None,
        "in_app_purchases": int(totals["in_app_purchases"]) if found["in_app_purchases"] else None,
        "product_page_conversion": conversion,
    }


_METRIC_COLUMNS = {
    "impressions": {"impressions", "appstoreimpressions", "appimpressions"},
    "product_page_views": {"productpageviews", "pageviews", "productpageview"},
    "first_time_downloads": {"firsttimedownloads", "firsttimedownload", "appunits", "appunit"},
    "redownloads": {"redownloads", "redownload"},
    "updates": {"updates", "manualupdates", "autoupdates"},
    "downloads": {"downloads", "totaldownloads"},
    "installs": {"installs", "installations", "totalinstalls"},
    "in_app_purchases": {"inapppurchases", "inapppurchase"},
}


def _empty_metrics() -> dict[str, None]:
    return {
        "impressions": None,
        "product_page_views": None,
        "first_time_downloads": None,
        "redownloads": None,
        "updates": None,
        "downloads": None,
        "installs": None,
        "proceeds_usd": None,
        "paying_users": None,
        "in_app_purchases": None,
        "product_page_conversion": None,
    }


def _add_metric(totals: dict[str, float], found: dict[str, bool], metric: str, value: float) -> None:
    totals[metric] += value
    found[metric] = True


def _first_number(row: dict[str, str], columns: set[str]) -> float | None:
    for column in columns:
        if column in row:
            return _to_number(row[column])
    return None


def _to_number(value: str | None) -> float | None:
    if value in (None, ""):
        return None
    cleaned = re.sub(r"[^0-9.\-]", "", str(value))
    if cleaned in ("", ".", "-"):
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def _normalize_header(value: str) -> str:
    return re.sub(r"[^a-z0-9]", "", value.lower())


def _norm_value(value: str | None) -> str:
    return _normalize_header(value or "")


def _looks_relevant_report(name: str) -> bool:
    n = name.lower()
    return any(word in n for word in ("app store", "download", "install", "discovery", "engagement", "page"))


def _instance_in_window(instance: dict, cutoff: date) -> bool:
    attrs = instance.get("attributes") or {}
    raw = attrs.get("granularity") or attrs.get("processingDate") or attrs.get("date")
    if not raw:
        return True
    try:
        return date.fromisoformat(str(raw)[:10]) >= cutoff
    except ValueError:
        return True
