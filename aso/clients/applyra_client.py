"""Applyra REST client — TRIMMED on purpose.

The Applyra MCP server returns ~6.6 KB per `inspect_keyword` (a top-20 app list
with icon URLs dominates at ~91%), of which the agent needs only difficulty /
traffic / KEI (~120 bytes). Feeding the raw payload to the agent — where it then
accumulates across every turn — is the token-quota hog.

So we bypass the MCP and call the REST API directly, returning only the few
fields the agent reasons over. ~98% fewer tokens per call.

REST: GET https://www.applyra.io/api/v1 ; auth header `X-API-Key`.
"""

from __future__ import annotations

import requests

from aso.config import AppConfig

BASE = "https://www.applyra.io/api/v1"


class ApplyraClient:
    def __init__(self, api_key: str):
        self._key = api_key

    @classmethod
    def for_app(cls, app: AppConfig) -> "ApplyraClient":
        key = app.secrets.applyra_key()
        if not key:
            raise RuntimeError("APPLYRA_ASO key not found in configured secrets")
        return cls(key)

    def _get(self, path: str, params: dict) -> dict:
        r = requests.get(
            f"{BASE}{path}",
            params={k: v for k, v in params.items() if v not in (None, "")},
            headers={"X-API-Key": self._key},
            timeout=30,
        )
        if r.status_code >= 400:
            raise RuntimeError(f"GET {path} -> {r.status_code}: {r.text[:200]}")
        return r.json().get("data", {})

    def inspect(self, keyword: str, country: str, lang: str, store: str = "ITUNES") -> dict:
        """Trimmed: only the fields the agent needs. Drops `ranking`,
        `related_keywords`, etc. (the 98% that's waste)."""
        d = self._get(
            "/keywords/inspect",
            {"keyword": keyword, "store": store, "country": country, "lang": lang},
        )
        kei = d.get("kei") or {}
        return {
            "keyword": d.get("keyword", keyword),
            "difficulty": d.get("difficulty_score"),
            "traffic": d.get("traffic_score"),
            "kei": kei.get("score"),
            "kei_level": kei.get("level"),
        }

    def autocomplete(self, prefix: str, country: str, lang: str, store: str = "ITUNES", limit: int = 15) -> list[str]:
        """Just the suggestion strings, capped."""
        d = self._get(
            "/autocomplete",
            {"store": store, "country": country, "lang": lang, "prefix": prefix},
        )
        items = d if isinstance(d, list) else d.get("suggestions") or d.get("results") or []
        out = []
        for it in items[:limit]:
            out.append(it if isinstance(it, str) else (it.get("keyword") or it.get("term") or ""))
        return [s for s in out if s]
