"""Appfigures rank client.

Used to protect existing winners: which keywords the app already ranks for in a
country, and how those ranks are moving. Applyra's trimmed REST client handles
opportunity research (difficulty/traffic/KEI). The two are complementary.

Endpoints (v2):
  /aso?products=<id>&countries=<CC>&group_by=keyword   -> ranked terms + delta
  /aso/stats?products=<id>&countries=<CC>              -> aggregate visibility

The API rejects ranges >14 days for hourly data, so the window is today-13d
(a 14-day inclusive span, the documented maximum).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

import requests

from aso.config import AppConfig

BASE = "https://api.appfigures.com/v2"


@dataclass
class RankedTerm:
    term: str
    position: int | None
    starting_position: int | None
    delta: int | None
    popularity: int | None
    competitiveness: int | None
    importance: float | None

    @property
    def is_rising(self) -> bool:
        return self.delta is not None and self.delta > 0


class AppfiguresClient:
    def __init__(self, pat: str, product_id: str):
        self._pat = pat
        self._product_id = product_id

    @classmethod
    def for_app(cls, app: AppConfig) -> "AppfiguresClient":
        pat = app.secrets.appfigures_pat()
        if not pat:
            raise RuntimeError("appfigures_pat not found in configured secrets file")
        return cls(pat, app.appfigures_product_id)

    def _get(self, path: str, params: dict) -> dict:
        r = requests.get(
            f"{BASE}{path}",
            params=params,
            headers={"Authorization": f"Bearer {self._pat}"},
            timeout=30,
        )
        if r.status_code >= 400:
            raise RuntimeError(f"GET {path} {params} -> {r.status_code}\n{r.text}")
        return r.json()

    @staticmethod
    def _window(days: int = 13) -> tuple[str, str]:
        end = date.today()
        return (end - timedelta(days=days)).isoformat(), end.isoformat()

    def ranked_terms(self, country: str) -> list[RankedTerm]:
        start, end = self._window()
        data = self._get(
            "/aso",
            {
                "products": self._product_id,
                "countries": country,
                "start_date": start,
                "end_date": end,
                "group_by": "keyword",
            },
        )
        out: list[RankedTerm] = []
        for r in data.get("results", []):
            imp = r.get("importance")
            out.append(
                RankedTerm(
                    term=r.get("keyword_term"),
                    position=r.get("position"),
                    starting_position=r.get("starting_position"),
                    delta=r.get("delta"),
                    popularity=r.get("popularity"),
                    competitiveness=r.get("competitiveness"),
                    importance=float(imp) if imp is not None else None,
                )
            )
        out.sort(key=lambda t: -(t.importance or 0))
        return out

    def stats(self, country: str) -> dict:
        start, end = self._window()
        return self._get(
            "/aso/stats",
            {"products": self._product_id, "countries": country, "start": start, "end": end},
        )
