"""Follow-up measurement for completed ASO proposal runs."""

from __future__ import annotations

import functools
import json
import logging
from datetime import date
from pathlib import Path

import anyio

from aso.clients.appfigures_client import AppfiguresClient
from aso.clients.sonar_client import SonarClient
from aso.clients.asc_analytics import ASCAnalyticsClient, collect_asc_analytics_snapshot
from aso.config import AppConfig, REPO_ROOT
from aso.engine.measurement import compare_measurement_terms, snapshot_terms
from aso.engine.protection import KeywordEvidence
from aso.markets import market_for

log = logging.getLogger("aso.measure")


def resolve_run_path(app: AppConfig, run: str) -> Path:
    path = Path(run)
    if path.exists():
        return path
    return REPO_ROOT / "runs" / app.name / run


async def measure_run(app: AppConfig, run: str | Path) -> Path:
    run_path = resolve_run_path(app, str(run))
    if not run_path.exists():
        raise FileNotFoundError(f"run not found: {run_path}")

    measured_on = date.today().isoformat()
    results: dict[str, dict] = {}
    for path in sorted(run_path.glob("*.json")):
        if path.name == "_run.json":
            continue
        data = json.loads(path.read_text())
        lifecycle = data.get("lifecycle") or {}
        if not lifecycle.get("measurement_eligible"):
            continue
        locale = data.get("locale") or path.stem
        baseline_terms = ((data.get("measurement") or {}).get("terms") or [])
        evidence, errors = await collect_keyword_evidence(app, locale)
        after_terms = snapshot_terms(locale, baseline_terms, evidence)
        results[locale] = {
            "locale": locale,
            "measured_on": measured_on,
            "recommended_check_on": (data.get("measurement") or {}).get("recommended_check_on"),
            "baseline_terms": baseline_terms,
            "after_terms": after_terms,
            "comparison": compare_measurement_terms(baseline_terms, after_terms),
            "source_errors": errors,
        }

    if not results:
        raise ValueError(
            "run has no ASC-verified applied locales; use `aso mark-applied` after metadata is live"
        )

    analytics = collect_asc_analytics_snapshot(
        ASCAnalyticsClient.for_app(app),
        app.asc_app_id,
        ensure_report_request=True,
    )
    analytics_out = run_path / f"analytics_after_{measured_on}.json"
    analytics_out.write_text(json.dumps(analytics.as_json(), ensure_ascii=False, indent=2))

    payload = {
        "app": app.name,
        "run": run_path.name,
        "measured_on": measured_on,
        "analytics": analytics.as_json(),
        "locales": results,
    }
    out = run_path / f"measurement_after_{measured_on}.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2))
    _write_report(run_path / f"measurement_report_{measured_on}.md", payload)
    return out


async def mark_run_applied(
    app: AppConfig,
    run: str | Path,
    *,
    version: str | None = None,
    locales: list[str] | None = None,
) -> list[str]:
    """Verify proposal fields against ASC, then enable follow-up measurement.

    This performs GETs only. It cannot publish metadata; it records that a manual
    application already happened and refreshes the rank baseline at that moment.
    """
    from aso.clients.asc_read import ASCReadClient
    from aso.engine.measurement import build_measurement_plan

    run_path = resolve_run_path(app, str(run))
    snapshot = ASCReadClient.for_app(app).metadata_snapshot(app.asc_app_id, version)
    selected = set(locales or [])
    marked: list[str] = []
    mismatches: list[str] = []
    for path in sorted(run_path.glob("*.json")):
        if path.name.startswith("_") or path.name in ("analytics_baseline.json", "features.json"):
            continue
        data = json.loads(path.read_text())
        locale = data.get("locale")
        if not locale or (selected and locale not in selected):
            continue
        if not (data.get("validation") or {}).get("ok"):
            mismatches.append(f"{locale}: proposal is not valid")
            continue
        proposed = data.get("proposed") or {}
        live = snapshot.metadata.get(locale) or {}
        expected = {
            "name": proposed.get("title") or "",
            "subtitle": proposed.get("subtitle") or "",
            "keywords": proposed.get("keywords") or "",
        }
        actual = {key: live.get(key) or "" for key in expected}
        if actual != expected:
            changed = ", ".join(key for key in expected if expected[key] != actual[key])
            mismatches.append(f"{locale}: ASC differs in {changed}")
            continue
        evidence, errors = await collect_keyword_evidence(app, locale)
        previous = (data.get("current") or {}).get("keywords") or ""
        measurement = build_measurement_plan(
            locale=locale,
            current_keyword_field=previous,
            proposed_keyword_field=expected["keywords"],
            evidence=evidence,
            source_errors=errors,
        )
        data["measurement"] = measurement.as_json()
        data["lifecycle"] = {
            "stage": "applied",
            "applied_to_app_store": True,
            "measurement_eligible": True,
            "asc_source": snapshot.source_json(),
        }
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2))
        marked.append(locale)
    if mismatches:
        raise ValueError("cannot mark applied: " + "; ".join(mismatches))
    if not marked:
        raise ValueError("no matching locale proposals found")
    return marked


async def collect_keyword_evidence(
    app: AppConfig, locale: str, research_session=None
) -> tuple[list[KeywordEvidence], list[str]]:
    if research_session is not None:
        return await research_session.evidence()
    evidence: list[KeywordEvidence] = []
    errors: list[str] = []
    market = market_for(locale)

    try:
        af = AppfiguresClient.for_app(app)
        ranked = await anyio.to_thread.run_sync(functools.partial(af.ranked_terms, market.country))
        evidence.extend(
            KeywordEvidence(
                term=t.term,
                source="appfigures",
                scope="country_only",
                rank=t.position,
                delta=t.delta,
                popularity=t.popularity,
            )
            for t in ranked
            if t.term
        )
        log.info("[%s] appfigures: %d ranked terms (%s)", locale, len(ranked), market.country)
    except Exception as e:
        errors.append(f"appfigures unavailable: {e}")
        log.warning("[%s] appfigures unavailable: %s", locale, _brief(e))


    if app.sonar_app_id:
        try:
            sonar = SonarClient.for_app(app)
            # include unranked tracked keywords too — those carry KEI/difficulty and
            # were previously covered by applyra_tracked (protection evidence).
            tracked = await anyio.to_thread.run_sync(
                functools.partial(sonar.ranked_terms, app.sonar_app_id, market.country, include_unranked=True)
            )
            evidence.extend(
                KeywordEvidence(
                    term=t.term,
                    source="sonar",
                    scope="locale_exact",
                    rank=t.rank,
                    kei=t.kei,
                    traffic=t.popularity,
                    difficulty=t.difficulty,
                    delta=t.delta,
                )
                for t in tracked
                if t.term
            )
            n_ranked = sum(1 for t in tracked if t.rank is not None)
            log.info("[%s] sonar tracked: %d terms (%d ranked, %s)", locale, len(tracked), n_ranked, market.country)
        except Exception as e:
            errors.append(f"sonar unavailable: {e}")
            log.warning("[%s] sonar unavailable: %s", locale, _brief(e))

    log.info("[%s] evidence total: %d terms from %d source(s)",
             locale, len(evidence), len({e.source for e in evidence}))
    return evidence, errors


def _brief(e: Exception, n: int = 140) -> str:
    s = str(e).replace("\n", " ")
    return s if len(s) <= n else s[:n] + "…"


def _write_report(path: Path, payload: dict) -> None:
    lines = [f"# ASO measurement follow-up — {payload['measured_on']}", ""]
    analytics = payload.get("analytics") or {}
    metrics = analytics.get("metrics") or {}
    lines.extend(
        [
            "## App Analytics",
            "",
            f"- Impressions: {metrics.get('impressions')}",
            f"- Product page views: {metrics.get('product_page_views')}",
            f"- First-time downloads: {metrics.get('first_time_downloads')}",
            f"- Redownloads: {metrics.get('redownloads')}",
            f"- Updates: {metrics.get('updates')}",
            f"- Product page conversion: {metrics.get('product_page_conversion')}",
            f"- Proceeds USD: {metrics.get('proceeds_usd')}",
            f"- Paying users: {metrics.get('paying_users')}",
            f"- In-app purchases: {metrics.get('in_app_purchases')}",
            f"- Source notes: {'; '.join(analytics.get('source_notes') or []) or 'none'}",
            f"- Source errors: {'; '.join(analytics.get('source_errors') or []) or 'none'}",
            "",
            "## Keyword Rank Follow-Up",
            "",
        ]
    )
    lines.append("| Locale | Improved | Declined | Missing after rank | Source errors |")
    lines.append("|---|---:|---:|---:|---|")
    for locale, data in payload["locales"].items():
        comparison = data.get("comparison") or []
        improved = sum(1 for row in comparison if (row.get("rank_delta") or 0) > 0)
        declined = sum(1 for row in comparison if (row.get("rank_delta") or 0) < 0)
        missing = sum(1 for row in comparison if row.get("after_rank") is None)
        errors = "; ".join(data.get("source_errors") or []) or "none"
        lines.append(f"| {locale} | {improved} | {declined} | {missing} | {errors} |")
    path.write_text("\n".join(lines) + "\n")
