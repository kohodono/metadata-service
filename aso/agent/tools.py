"""Provider-neutral research tools for a propose session, scoped to one locale.

Research is backed by Sonar (trysonar.app): one `keyword_search` call gives difficulty +
popularity + suggestions, replacing Applyra's separate inspect/autocomplete (which time
out). Ranks come from Appfigures (gated) → Sonar fallback. Each tool is a `ToolSpec`; the
active provider adapts it to its SDK. Handlers return a JSON-string payload.

Country + language are bound per locale, so the agent only passes the keyword.
"""

from __future__ import annotations

import functools
import json
<<<<<<< HEAD
import sys
=======
import logging
from dataclasses import dataclass, field
>>>>>>> e7a6cf6 (fixes, final proposition)

import anyio

from aso.agent.provider import ToolSpec
from aso.clients.appfigures_client import AppfiguresClient
from aso.clients.sonar_client import SonarClient, SonarResearch
from aso.config import AppConfig
from aso.engine.discovery import discover_candidates
from aso.engine.features import FeatureInventory
from aso.engine.protection import KeywordEvidence
from aso.markets import market_for

<<<<<<< HEAD
# locale -> Appfigures/Applyra country code
LOCALE_COUNTRIES = {
    "en-US": "US", "en-CA": "CA", "en-GB": "GB", "en-AU": "AU",
    "es-ES": "ES", "es-MX": "MX", "de-DE": "DE", "fr-FR": "FR",
    "fr-CA": "CA", "pt-BR": "BR", "ru": "RU", "ja": "JP",
    "ko": "KR", "zh-Hans": "CN",
    # new locales (app localized these in 2026-06)
    "zh-Hant": "TW", "th": "TH", "tr": "TR", "id": "ID",
    "pl": "PL", "vi": "VN", "it": "IT",
}
=======
log = logging.getLogger("aso.agent.tools")
>>>>>>> e7a6cf6 (fixes, final proposition)

APPFIGURES_TOP = 12  # cap discovered ranks fed to the agent


@dataclass
class ResearchSession:
    """One locale/run research snapshot shared by the agent and validators.

    Rank APIs are deliberately fetched once. This prevents the proposal and the
    protection pass from seeing different data, and avoids spending Sonar credits
    twice for the same locale.
    """

    app: AppConfig
    locale: str
    current: dict
    features: FeatureInventory
    source_errors: list[str] = field(default_factory=list)
    discovery_reports: list[dict] = field(default_factory=list)
    _loaded_performance: bool = False
    _appfigures_terms: list = field(default_factory=list)
    _sonar_terms: list = field(default_factory=list)

<<<<<<< HEAD
    def _payload(source: str, rows: list[dict]):
        body = {"source": source, "keywords": rows}
        return {"content": [{"type": "text", "text": json.dumps(body, ensure_ascii=False)}]}

    @tool(
        "inspect_keyword",
        "Keyword opportunity in THIS locale: difficulty (0-100), traffic (0-100), "
        "KEI, plus a few `related` keyword ideas (discovery, same call). Lower "
        "difficulty at similar traffic = better. Pass just the keyword.",
        {"keyword": str},
    )
    async def inspect_keyword(args):
        d = await anyio.to_thread.run_sync(
            functools.partial(applyra.inspect, args["keyword"], country, locale)
=======
    def __post_init__(self) -> None:
        market = market_for(self.locale)
        self.market = market
        self.sonar = None
        self.research = None
        self.appfigures = None
        try:
            self.sonar = SonarClient.for_app(self.app)
            self.research = SonarResearch(self.sonar)
        except Exception as e:
            self.source_errors.append(f"sonar unavailable: {e}")
        try:
            self.appfigures = AppfiguresClient.for_app(self.app)
        except Exception as e:
            self.source_errors.append(f"appfigures unavailable: {e}")

    async def load_performance(self) -> None:
        if self._loaded_performance:
            return
        self._loaded_performance = True
        try:
            if self.appfigures is None:
                raise RuntimeError("client not configured")
            self._appfigures_terms = await anyio.to_thread.run_sync(
                self.appfigures.ranked_terms, self.market.country
            )
        except Exception as e:
            self.source_errors.append(f"appfigures_ranked unavailable: {e}")
            log.warning("[%s] appfigures ranks unavailable: %s", self.locale, e)

        if self.app.sonar_app_id and self.sonar is not None:
            try:
                self._sonar_terms = await anyio.to_thread.run_sync(
                    functools.partial(
                        self.sonar.ranked_terms,
                        self.app.sonar_app_id,
                        self.market.country,
                        include_unranked=True,
                    )
                )
            except Exception as e:
                self.source_errors.append(f"sonar performance unavailable: {e}")
                log.warning("[%s] sonar performance unavailable: %s", self.locale, e)

    async def performance_payload(self) -> str:
        await self.load_performance()
        appfigures_rows = [
                {"term": t.term, "rank": t.position, "popularity": t.popularity, "delta": t.delta}
                for t in self._appfigures_terms[:APPFIGURES_TOP]
                if t.term and t.position is not None
            ]
        if appfigures_rows:
            rows = appfigures_rows
            source = "appfigures_ranked"
        else:
            rows = [
                {"term": t.term, "rank": t.rank, "kei": t.kei,
                 "difficulty": t.difficulty, "traffic": t.popularity, "delta": t.delta}
                for t in self._sonar_terms if t.rank is not None
            ][:APPFIGURES_TOP]
            source = "sonar_ranked" if rows else "unavailable"
        return json.dumps(
            {
                "kind": "ranked_search_terms",
                "source": source,
                "important": "These are search queries with observed rank, not App Store metadata keywords.",
                "terms": rows,
                "source_errors": self.source_errors,
            },
            ensure_ascii=False,
>>>>>>> e7a6cf6 (fixes, final proposition)
        )

<<<<<<< HEAD
    @tool(
        "autocomplete",
        "Real App Store search suggestions starting with a prefix, in THIS locale. "
        "Use to discover what users actually search. Pass just the prefix.",
        {"prefix": str},
    )
    async def autocomplete(args):
        sugg = await anyio.to_thread.run_sync(
            functools.partial(applyra.autocomplete, args["prefix"], country, locale)
        )
        return {"content": [{"type": "text", "text": json.dumps(sugg, ensure_ascii=False)}]}

    @tool(
        "appfigures_ranked",
        "CURRENT keyword performance for this app in this locale: the keywords it "
        "already ranks for / tracks, with rank and KEI. Use this to protect winners "
        "— never drop a ranking or high-KEI term for an unproven new one. The result "
        "carries a `source`: 'appfigures' (live ranks) or 'applyra_tracked' (fallback) "
        "or 'unavailable' (no rank data — say so in your reasoning). No arguments.",
        {},
    )
    async def appfigures_ranked(args):
        # Primary: Appfigures live ranks. Fallback: Applyra tracked keywords (rank +
        # KEI), which is reliable when the Appfigures account hits its quota.
        try:
            terms = (await anyio.to_thread.run_sync(af.ranked_terms, country))[:APPFIGURES_TOP]
            if terms:
                rows = [
                    {"term": t.term, "pos": t.position, "pop": t.popularity, "delta": t.delta}
                    for t in terms
                ]
                return _payload("appfigures", rows)
        except Exception as e:  # appfigures down/over-quota -> fall back, don't fail the locale
            print(f"  [{locale}] appfigures_ranked failed ({e}); falling back to Applyra", file=sys.stderr)

        if app.applyra_app_id:
            try:
                tracked = await anyio.to_thread.run_sync(
                    functools.partial(applyra.tracked_keywords, app.applyra_app_id, country, locale)
                )
                if tracked:
                    rows = [
                        {"term": t["keyword"], "rank": t["rank"], "kei": t["kei"],
                         "difficulty": t["difficulty"], "traffic": t["traffic"]}
                        for t in tracked[:APPFIGURES_TOP]
                    ]
                    return _payload("applyra_tracked", rows)
            except Exception as e:
                print(f"  [{locale}] applyra tracked_keywords failed ({e})", file=sys.stderr)

        print(f"  [{locale}] no rank data available from any source", file=sys.stderr)
        return _payload("unavailable", [])
=======
    async def evidence(self) -> tuple[list[KeywordEvidence], list[str]]:
        await self.load_performance()
        evidence = [
            KeywordEvidence(
                term=t.term, source="appfigures_ranked", scope="country_only",
                rank=t.position, delta=t.delta, popularity=t.popularity,
            )
            for t in self._appfigures_terms if t.term and t.position is not None
        ]
        evidence.extend(
            KeywordEvidence(
                term=t.term,
                source="sonar_ranked" if t.rank is not None else "sonar_tracked",
                scope="locale_exact",
                rank=t.rank,
                kei=t.kei,
                traffic=t.popularity,
                difficulty=t.difficulty,
                delta=t.delta,
            )
            for t in self._sonar_terms if t.term
        )
        return evidence, list(self.source_errors)
>>>>>>> e7a6cf6 (fixes, final proposition)

    def as_json(self) -> dict:
        return {
            "locale": self.locale,
            "ranked_search_terms": [
                {"term": t.term, "rank": t.position, "popularity": t.popularity,
                 "delta": t.delta, "source": "appfigures_ranked"}
                for t in self._appfigures_terms if t.term and t.position is not None
            ] + [
                {"term": t.term, "rank": t.rank, "kei": t.kei,
                 "traffic": t.popularity, "difficulty": t.difficulty,
                 "delta": t.delta, "source": "sonar_ranked"}
                for t in self._sonar_terms if t.term and t.rank is not None
            ],
            "tracked_terms": [
                {"term": t.term, "kei": t.kei, "traffic": t.popularity,
                 "difficulty": t.difficulty, "source": "sonar_tracked"}
                for t in self._sonar_terms if t.term and t.rank is None
            ],
            "discovery": self.discovery_reports,
            "source_errors": list(self.source_errors),
        }


def build_research_session(
    app: AppConfig, locale: str, current: dict, features: FeatureInventory
) -> ResearchSession:
    return ResearchSession(app=app, locale=locale, current=current, features=features)


def build_engine_tools(
    app: AppConfig,
    locale: str,
    current: dict | None = None,
    features: FeatureInventory | None = None,
    session: ResearchSession | None = None,
) -> list[ToolSpec]:
    """Provider-neutral research tools bound to one app+locale."""
    session = session or build_research_session(
        app, locale, current or {}, features or FeatureInventory()
    )
    market = session.market
    country = market.country
    lang = market.lang
    research = session.research

    def unavailable_payload(tool: str, error: Exception | str) -> str:
        message = f"{tool} unavailable: {error}"
        session.source_errors.append(message)
        return json.dumps({"kind": "research_error", "tool": tool, "error": str(error)}, ensure_ascii=False)

    async def inspect_keyword(args) -> str:
        if research is None:
            return unavailable_payload("inspect_keyword", "Sonar not configured")
        try:
            d = await anyio.to_thread.run_sync(
                functools.partial(research.inspect, args["keyword"], country, lang)
            )
            return json.dumps(d, ensure_ascii=False)
        except Exception as e:
            return unavailable_payload("inspect_keyword", e)

    async def autocomplete(args) -> str:
        if research is None:
            return unavailable_payload("autocomplete", "Sonar not configured")
        try:
            sugg = await anyio.to_thread.run_sync(
                functools.partial(research.autocomplete, args["prefix"], country, lang)
            )
            return json.dumps(sugg, ensure_ascii=False)
        except Exception as e:
            return unavailable_payload("autocomplete", e)

    async def discover_keywords(args) -> str:
        if research is None:
            return unavailable_payload("discover_keywords", "Sonar not configured")
        requested = [s.strip() for s in (args.get("seed_terms") or "").split(",") if s.strip()]
        report = await anyio.to_thread.run_sync(
            functools.partial(
                discover_candidates,
                applyra=research,  # KeywordResearchClient — now Sonar-backed
                country=country,
                lang=lang,
                locale=locale,
                current=current or {},
                features=features or FeatureInventory(),
                seeds=requested,
            )
        )
        session.discovery_reports.append(report.as_json())
        return json.dumps(report.as_json(), ensure_ascii=False)

    async def appfigures_ranked(args) -> str:
        return await session.performance_payload()

    return [
        ToolSpec("inspect_keyword",
                 "Keyword opportunity in THIS locale: difficulty (0-100), traffic/popularity (0-100), "
                 "KEI, plus a few `related` keyword ideas (same call). Lower difficulty at similar "
                 "traffic = better. Pass just the keyword.",
                 {"keyword": str}, inspect_keyword),
        ToolSpec("autocomplete",
                 "Real App Store search suggestions for a prefix, in THIS locale. Use to discover "
                 "what users actually search. Pass just the prefix.",
                 {"prefix": str}, autocomplete),
        ToolSpec("discover_keywords",
                 "Broader discovery for THIS locale. Builds a compact candidate universe from current "
                 "metadata, honest feature seeds, and Sonar keyword-search (difficulty/traffic for "
                 "each). Optionally pass comma-separated locale-native seed_terms. Use once before "
                 "finalizing; appfigures_ranked is the protection source, not discovery.",
                 {"seed_terms": str}, discover_keywords),
        ToolSpec("appfigures_ranked",
                 "RANKED SEARCH TERMS: queries where this app has an observed rank. These are NOT the "
                 "keywords installed in App Store Connect and are NOT a complete metadata roster. Use "
                 "rank only as performance evidence; `sonar_tracked` without rank is not a winner. "
                 "The payload states its source and any errors. No arguments.",
                 {}, appfigures_ranked),
    ]
