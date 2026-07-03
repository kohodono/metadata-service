"""Read-only App Store Connect client.

Ported from currency-converter/analytics/aso/asc.py into an importable, per-app
class. GET-only by construction: there is no method here that issues anything
other than a GET, so it cannot mutate App Store metadata. Writes live in the
separate, explicitly-guarded `asc_write` module (phase 3).
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import jwt
import requests

from aso.config import AppConfig

BASE = "https://api.appstoreconnect.apple.com/v1"

# Apple has used both names for the live/distributable state. Prefer these when
# the caller did not explicitly choose a release; draft metadata must never be
# silently presented to the agent as the live App Store baseline.
LIVE_VERSION_STATES = {"READY_FOR_SALE", "READY_FOR_DISTRIBUTION"}


@dataclass(frozen=True)
class ASCMetadataSnapshot:
    metadata: dict[str, dict]
    version: str
    version_id: str
    version_state: str
    fetched_at: str

    def source_json(self) -> dict:
        return {
            "kind": "app_store_connect_metadata",
            "version": self.version,
            "version_id": self.version_id,
            "version_state": self.version_state,
            "fetched_at": self.fetched_at,
        }


class ASCReadClient:
    def __init__(self, issuer_id: str, key_id: str, private_key_pem: str):
        self._issuer_id = issuer_id
        self._key_id = key_id
        self._private_key = private_key_pem

    @classmethod
    def for_app(cls, app: AppConfig) -> "ASCReadClient":
        s = app.secrets
        return cls(s.asc_issuer_id, s.asc_key_id, s.asc_private_key())

    def _token(self) -> str:
        now = int(time.time())
        payload = {
            "iss": self._issuer_id,
            "iat": now,
            "exp": now + 15 * 60,
            "aud": "appstoreconnect-v1",
        }
        return jwt.encode(
            payload,
            self._private_key,
            algorithm="ES256",
            headers={"kid": self._key_id, "typ": "JWT"},
        )

    def get(self, path: str, params: dict | None = None) -> dict:
        url = path if path.startswith("http") else f"{BASE}{'' if path.startswith('/') else '/'}{path}"
        r = requests.get(
            url,
            params=params,
            headers={"Authorization": f"Bearer {self._token()}"},
            timeout=30,
        )
        if r.status_code >= 400:
            raise RuntimeError(f"GET {url} -> {r.status_code}\n{r.text}")
        return r.json()

    # --- convenience reads used by the pipeline -------------------------------

    def app(self, app_id: str) -> dict:
        return self.get(f"/apps/{app_id}")

    def app_infos(self, app_id: str) -> dict:
        return self.get(f"/apps/{app_id}/appInfos")

    def app_info_localizations(self, app_info_id: str) -> dict:
        return self.get(f"/appInfos/{app_info_id}/appInfoLocalizations", {"limit": 50})

    def versions(self, app_id: str, limit: int = 10) -> dict:
        return self.get(f"/apps/{app_id}/appStoreVersions", {"limit": limit})

    def version_localizations(self, version_id: str) -> dict:
        return self.get(
            f"/appStoreVersions/{version_id}/appStoreVersionLocalizations",
            {"limit": 50},
        )

    def in_app_events(self, app_id: str) -> dict:
        return self.get(f"/apps/{app_id}/appEvents", {"limit": 50})

    def analytics_report_requests(self, app_id: str) -> dict:
        return self.get(f"/apps/{app_id}/analyticsReportRequests", {"limit": 50})

    def analytics_reports(self, request_id: str) -> dict:
        return self.get(f"/analyticsReportRequests/{request_id}/reports", {"limit": 50})

    def analytics_report_instances(self, report_id: str) -> dict:
        return self.get(f"/analyticsReports/{report_id}/instances", {"limit": 50})

    def analytics_report_segments(self, instance_id: str) -> dict:
        return self.get(f"/analyticsReportInstances/{instance_id}/segments", {"limit": 50})

    # --- higher-level: current metadata per locale ----------------------------

    def list_versions(self, app_id: str) -> list[dict]:
        """Return [{version, state, id}] newest-first, for the release picker."""
        out = []
        for v in self.versions(app_id).get("data", []):
            a = v.get("attributes", {})
            out.append(
                {
                    "version": a.get("versionString"),
                    "state": a.get("appStoreState") or a.get("state"),
                    "id": v["id"],
                }
            )
        out.sort(key=lambda x: _ver_key(x["version"] or "0"), reverse=True)
        return out

    def metadata_snapshot(self, app_id: str, version_string: str | None = None) -> ASCMetadataSnapshot:
        """Return {locale: {name, subtitle, keywords, promotionalText, description,
        whatsNew}} for the given version (default: newest) + live app info.

        name/subtitle come from appInfoLocalizations; the rest from the chosen
        version's appStoreVersionLocalizations.
        """
        out: dict[str, dict] = {}

        # name + subtitle from the live app info (prefer a READY state record).
        infos = self.app_infos(app_id).get("data", [])
        infos.sort(key=lambda ai: "READY" in (ai.get("attributes", {}).get("state") or ""), reverse=True)
        if infos:
            for loc in self.app_info_localizations(infos[0]["id"]).get("data", []):
                a = loc.get("attributes", {})
                out.setdefault(a.get("locale", ""), {}).update(
                    name=a.get("name"), subtitle=a.get("subtitle")
                )

        # keywords/promo/description/whatsNew from the chosen (or newest) version.
        versions = self.versions(app_id).get("data", [])
        versions.sort(key=lambda v: _ver_key(v.get("attributes", {}).get("versionString", "0")), reverse=True)
        chosen = None
        if version_string:
            chosen = next(
                (v for v in versions if v.get("attributes", {}).get("versionString") == version_string),
                None,
            )
            if chosen is None:
                available = ", ".join(
                    v.get("attributes", {}).get("versionString", "?") for v in versions
                ) or "none"
                raise ValueError(
                    f"App Store Connect version {version_string!r} not found; available: {available}"
                )
        else:
            chosen = next(
                (
                    v for v in versions
                    if _version_state(v) in LIVE_VERSION_STATES
                ),
                None,
            )
            if chosen is None:
                raise ValueError(
                    "no live App Store version found; choose base_version explicitly for draft metadata"
                )

        for loc in self.version_localizations(chosen["id"]).get("data", []):
            a = loc.get("attributes", {})
            out.setdefault(a.get("locale", ""), {}).update(
                keywords=a.get("keywords"),
                promotionalText=a.get("promotionalText"),
                description=a.get("description"),
                whatsNew=a.get("whatsNew"),
            )
        attrs = chosen.get("attributes", {})
        return ASCMetadataSnapshot(
            metadata=out,
            version=attrs.get("versionString") or "",
            version_id=chosen.get("id") or "",
            version_state=_version_state(chosen),
            fetched_at=datetime.now(timezone.utc).isoformat(),
        )

    def current_metadata(self, app_id: str, version_string: str | None = None) -> dict[str, dict]:
        """Backward-compatible metadata-only view of :meth:`metadata_snapshot`."""
        return self.metadata_snapshot(app_id, version_string).metadata


def _ver_key(s: str) -> tuple:
    parts = []
    for chunk in str(s).split("."):
        parts.append(int(chunk) if chunk.isdigit() else 0)
    return tuple(parts)


def _version_state(version: dict) -> str:
    attrs = version.get("attributes", {})
    return attrs.get("appStoreState") or attrs.get("state") or "UNKNOWN"
