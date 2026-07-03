"""Sonar (trysonar.app) ASO client.

Sonar is the live rank source: it reports which keywords the app actually ranks
for in each storefront — including terms that are NOT in the keyword field — plus
popularity/difficulty. That "keywords you rank for but don't target" signal is
exactly what Appfigures gates behind a paid ASO tier (its `/aso` returns 400
"Granularity not allowed for account"). Sonar is added ALONGSIDE Appfigures and
Applyra, not as a replacement.

REST: GET https://trysonar.app/api/v1 ; auth header `Authorization: Bearer aso_...`.
Cursor-paginated. KEI is computed as popularity/difficulty to match Applyra's
formula, so scores are comparable across sources.
"""

from __future__ import annotations

from dataclasses import dataclass

import requests

from aso.config import AppConfig

BASE = "https://trysonar.app/api/v1"


@dataclass
class SonarTerm:
    term: str
    country: str | None
    rank: int | None
    popularity: int | None
    difficulty: int | None
    kei: float | None
    delta: int | None = None
    results_count: int | None = None


class SonarClient:
    def __init__(self, api_key: str):
        self._key = api_key

    @classmethod
    def for_app(cls, app: AppConfig) -> "SonarClient":
        key = app.secrets.sonar_key()
        if not key:
            raise RuntimeError("SONAR_KEY not found in configured secrets")
        return cls(key)

    def _get(self, path: str, params: dict | None = None, timeout: int = 30) -> dict:
        r = requests.get(
            f"{BASE}{path}",
            params=params or {},
            headers={"Authorization": f"Bearer {self._key}"},
            timeout=timeout,
        )
        if r.status_code >= 400:
            raise RuntimeError(f"GET {path} -> {r.status_code}: {r.text[:200]}")
        return r.json()

    def _paged(self, path: str, max_pages: int = 20) -> list[dict]:
        """Follow Sonar's cursor pagination (`pagination.next_cursor`)."""
        out: list[dict] = []
        cursor: str | None = None
        for _ in range(max_pages):
            body = self._get(path, {"cursor": cursor} if cursor else {})
            out.extend(body.get("data") or [])
            pg = body.get("pagination") or {}
            if pg.get("has_more") and pg.get("next_cursor"):
                cursor = pg["next_cursor"]
            else:
                break
        return out

    def list_apps(self) -> list[dict]:
        return self._get("/apps").get("data") or []

    def app_keywords(self, app_id: str) -> list[dict]:
        """Tracked keywords with popularity/difficulty/results_count (all countries)."""
        return self._paged(f"/apps/{app_id}/keywords")

    def app_rankings(self, app_id: str) -> list[dict]:
        """Per-keyword rank history ({rank, measured_at})."""
        return self._paged(f"/apps/{app_id}/rankings")

    def ranked_terms(self, app_id: str, country: str | None = None,
                     include_unranked: bool = False) -> list[SonarTerm]:
        """Keywords the app currently ranks for, optionally scoped to one country.

        Joins tracked-keyword metrics (popularity/difficulty) with ranking history
        (current rank = newest `measured_at`). Only terms with a live rank are
        returned, best (lowest) rank first. KEI = popularity/difficulty (Applyra's
        formula) so it is comparable across sources.
        """
        ranks_by_id = {r.get("keyword_id"): r for r in self.app_rankings(app_id)}
        rows: list[SonarTerm] = []
        for k in self.app_keywords(app_id):
            cc = k.get("country") or ""
            if country and cc.upper() != country.upper():
                continue
            ranking = ranks_by_id.get(k.get("keyword_id")) or {}
            rank, delta = _latest_rank(ranking.get("history"))
            if rank is None and not include_unranked:
                continue  # default: only terms it actually ranks for
            pop, diff = k.get("popularity"), k.get("difficulty")
            kei = round(pop / diff, 2) if diff and pop is not None else None
            rows.append(
                SonarTerm(
                    term=k.get("keyword") or "",
                    country=cc or None,
                    rank=rank,
                    popularity=pop,
                    difficulty=diff,
                    kei=kei,
                    delta=delta,
                    results_count=k.get("results_count"),
                )
            )
        rows.sort(key=lambda t: t.rank if t.rank is not None else 10**9)
        return [r for r in rows if r.term]

    def keyword_search(self, query: str, country: str, store: str = "ios",
                       lang: str | None = None, limit: int = 15) -> list[dict]:
        """Keyword research for a query/prefix: difficulty + popularity + suggestions.

        Replaces Applyra inspect+autocomplete in one call. Normalized rows carry KEI
        = popularity/difficulty, so scores match the rest of Sonar.
        """
        body = self._get(
            "/keywords/search",
            {"q": query, "store": store, "country": (country or "").lower(), "lang": lang},
        )
        rows = body.get("data") if isinstance(body, dict) else (body or [])
        out: list[dict] = []
        for r in (rows or [])[:limit]:
            pop, diff = r.get("popularity"), r.get("difficulty")
            kei = round(pop / diff, 2) if diff and pop is not None else None
            kw = r.get("keyword") or ""
            if kw:
                out.append({"keyword": kw, "difficulty": diff, "traffic": pop,
                            "kei": kei, "results_count": r.get("results_count")})
        return out


class SonarResearch:
    """Adapts Sonar keyword-search to the discovery `KeywordResearchClient` protocol
    (inspect / autocomplete / niche_analysis) — a drop-in replacement for the Applyra
    client. Caches per query within its lifetime so inspect+niche on the same seed
    cost one API call.
    """

    def __init__(self, sonar: "SonarClient", store: str = "ios"):
        self._sonar = sonar
        self._store = store
        self._cache: dict[tuple, list[dict]] = {}

    def _search(self, query: str, country: str, lang: str | None) -> list[dict]:
        key = ((query or "").lower().strip(), (country or "").upper())
        if key not in self._cache:
            self._cache[key] = self._sonar.keyword_search(query, country, self._store, lang)
        return self._cache[key]

    def inspect(self, keyword: str, country: str, lang: str, store: str = "ITUNES") -> dict:
        rows = self._search(keyword, country, lang)
        kl = (keyword or "").lower().strip()
        exact = next((r for r in rows if r["keyword"].lower() == kl), rows[0] if rows else {})
        related = [r["keyword"] for r in rows if r["keyword"].lower() != kl][:6]
        return {"keyword": keyword, "difficulty": exact.get("difficulty"),
                "traffic": exact.get("traffic"), "kei": exact.get("kei"),
                "kei_level": None, "related": related}

    def autocomplete(self, prefix: str, country: str, lang: str, store: str = "ITUNES", limit: int = 15) -> list[str]:
        return [r["keyword"] for r in self._search(prefix, country, lang)][:limit]

    def niche_analysis(self, topic: str, country: str, lang: str, store: str = "ITUNES", limit: int = 20) -> list[dict]:
        return self._search(topic, country, lang)[:limit]


def _latest_rank(history) -> tuple[int | None, int | None]:
    """Current rank (newest measured_at) + delta vs the prior point.

    Sonar history entries are {rank, measured_at}; ordering isn't guaranteed, so
    sort by date. delta > 0 means the rank improved (position number went down).
    """
    if not isinstance(history, list):
        return None, None
    pts = [h for h in history if isinstance(h, dict) and h.get("rank") is not None]
    if not pts:
        return None, None
    pts.sort(key=lambda h: str(h.get("measured_at") or ""))
    newest = pts[-1]["rank"]
    delta = pts[-2]["rank"] - newest if len(pts) >= 2 and pts[-2].get("rank") is not None else None
    return newest, delta
