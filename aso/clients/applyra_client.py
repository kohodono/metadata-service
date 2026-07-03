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


def scope_tracked_rows(rows: list[dict], country: str, lang: str) -> list[dict]:
    """Filter the app's tracked-keyword rows to one locale and trim to the fields
    the agent reasons over, best opportunity first.

    The list endpoint returns every locale and ignores the country filter, so we
    scope client-side by storefront country AND language family — the latter
    disambiguates locales that share a country (e.g. en-CA vs fr-CA). KEI is
    computed as traffic/difficulty (Applyra's formula; the list endpoint omits it).
    """
    lang_prefix = lang.split("-")[0].lower()
    out: list[dict] = []
    for r in rows:
        if (r.get("country") or "").upper() != country.upper():
            continue
        if (r.get("lang") or "").split("-")[0].lower() != lang_prefix:
            continue
        diff = r.get("difficulty_score")
        traf = r.get("traffic_score")
        kei = round(traf / diff, 2) if diff and traf is not None else None
        out.append(
            {
                "keyword": r.get("keyword"),
                "difficulty": diff,
                "traffic": traf,
                "kei": kei,
                "rank": r.get("current_rank"),
            }
        )
    out.sort(key=lambda x: (-(x["kei"] or 0), -(x["traffic"] or 0)))
    return out


class ApplyraClient:
    def __init__(self, api_key: str):
        self._key = api_key

    @classmethod
    def for_app(cls, app: AppConfig) -> "ApplyraClient":
        key = app.secrets.applyra_key()
        if not key:
            raise RuntimeError("APPLYRA_ASO key not found in configured secrets")
        return cls(key)

    def _get(self, path: str, params: dict, timeout: int = 30) -> dict:
        r = requests.get(
            f"{BASE}{path}",
            params={k: v for k, v in params.items() if v not in (None, "")},
            headers={"X-API-Key": self._key},
            timeout=timeout,
        )
        if r.status_code >= 400:
            raise RuntimeError(f"GET {path} -> {r.status_code}: {r.text[:200]}")
        return r.json().get("data", {})

    def inspect(self, keyword: str, country: str, lang: str, store: str = "ITUNES") -> dict:
        """Trimmed: the scores the agent reasons over, plus a few related-keyword
        strings for discovery. Drops the `ranking` app list (the 91% that's waste)."""
        d = self._get(
            "/keywords/inspect",
            {"keyword": keyword, "store": store, "country": country, "lang": lang},
        )
        kei = d.get("kei") or {}
        related = []
        for r in d.get("related_keywords") or []:
            term = r.get("keyword") if isinstance(r, dict) else r
            if term and term != keyword:
                related.append(term)
        return {
            "keyword": d.get("keyword", keyword),
            "difficulty": d.get("difficulty_score"),
            "traffic": d.get("traffic_score"),
            "kei": kei.get("score"),
            "kei_level": kei.get("level"),
            "related": related[:6],  # discovery ideas; same response, no extra call
        }

    def tracked_keywords(self, app_internal_id: str, country: str, lang: str) -> list[dict]:
        """Keywords already tracked for this app in THIS locale, with current rank
        and KEI. This is the reliable 'what we already rank for' source (Applyra),
        used as a fallback when Appfigures rank discovery is unavailable.

        KEI is computed as traffic/difficulty (Applyra's own formula; verified
        against the dashboard, e.g. бат 96/36 = 2.67) since the list endpoint
        returns the two scores but not the KEI object.
        """
        d = self._get("/keywords", {"app_id": app_internal_id, "per_page": 1000})
        rows = d if isinstance(d, list) else d.get("data") or d.get("keywords") or []
        return scope_tracked_rows(rows, country, lang)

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

    def niche_analysis(
        self,
        topic: str,
        country: str,
        lang: str,
        store: str = "ITUNES",
        limit: int = 20,
    ) -> list[dict]:
        """Wide keyword discovery from Applyra's niche analysis endpoint.

        REST docs/dashboard route points to the same API base; live validation
        confirmed `/niches` requires `topic` and `store`, and accepts the same
        locale params as inspect/autocomplete. The endpoint can be slow because
        it computes broader niche ideas, so discovery calls it sparingly.
        """
        d = self._get(
            "/niches",
            {"topic": topic, "store": store, "country": country, "lang": lang},
            timeout=125,
        )
        rows = _extract_rows(d)
        out: list[dict] = []
        for row in rows:
            item = _normalize_keyword_row(row)
            if item:
                out.append(item)
            if len(out) >= limit:
                break
        return out


def _extract_rows(value) -> list:
    if isinstance(value, list):
        return value
    if not isinstance(value, dict):
        return []

    clusters = value.get("clusters")
    if isinstance(clusters, list):
        rows = []
        for cluster in clusters:
            if not isinstance(cluster, dict):
                continue
            keywords = cluster.get("keywords")
            if isinstance(keywords, list):
                rows.extend(keywords)
        if rows:
            return rows

    preferred_keys = (
        "keywords",
        "keyword_ideas",
        "keywordIdeas",
        "suggestions",
        "results",
        "opportunities",
        "niches",
        "terms",
        "related_keywords",
        "relatedKeywords",
    )
    for key in preferred_keys:
        child = value.get(key)
        if isinstance(child, list):
            return child
        if isinstance(child, dict):
            rows = _extract_rows(child)
            if rows:
                return rows

    for child in value.values():
        rows = _extract_rows(child)
        if rows:
            return rows
    return []


def _normalize_keyword_row(row) -> dict | None:
    if isinstance(row, str):
        term = row.strip()
        return {"keyword": term} if term else None
    if not isinstance(row, dict):
        return None

    term = (
        row.get("keyword")
        or row.get("term")
        or row.get("query")
        or row.get("phrase")
        or row.get("name")
    )
    if not term:
        return None

    difficulty = row.get("difficulty") or row.get("difficulty_score") or row.get("difficultyScore")
    traffic = row.get("traffic") or row.get("traffic_score") or row.get("trafficScore")
    kei = row.get("kei")
    kei_score = kei.get("score") if isinstance(kei, dict) else kei
    kei_level = kei.get("level") if isinstance(kei, dict) else row.get("kei_level")
    if kei_score in (None, "") and difficulty and traffic:
        try:
            kei_score = round(float(traffic) / float(difficulty), 2)
        except (TypeError, ValueError, ZeroDivisionError):
            kei_score = None
    return {
        "keyword": str(term).strip(),
        "difficulty": difficulty,
        "traffic": traffic,
        "kei": kei_score or row.get("kei_score"),
        "kei_level": kei_level,
    }
