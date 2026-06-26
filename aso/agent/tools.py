"""In-process MCP tools for a propose session, scoped to one locale.

All research goes through these local tools — the agent never talks to the raw
Applyra MCP server, whose `inspect_keyword` payload is ~6.6 KB (98% waste) and
would accumulate across turns. Here Applyra is called over REST and trimmed to
the few fields that matter, so each result is ~100 bytes instead of ~6.6 KB.

Country + language are bound per locale, so the agent only passes the keyword.
"""

from __future__ import annotations

import functools
import json

import anyio
from claude_agent_sdk import create_sdk_mcp_server, tool

from aso.clients.appfigures_client import AppfiguresClient
from aso.clients.applyra_client import ApplyraClient
from aso.config import AppConfig

# locale -> Appfigures/Applyra country code
LOCALE_COUNTRIES = {
    "en-US": "US", "en-CA": "CA", "en-GB": "GB", "en-AU": "AU",
    "es-ES": "ES", "es-MX": "MX", "de-DE": "DE", "fr-FR": "FR",
    "fr-CA": "CA", "pt-BR": "BR", "ru": "RU", "ja": "JP",
    "ko": "KR", "zh-Hans": "CN",
}

APPFIGURES_TOP = 12  # cap discovered ranks fed to the agent


def country_for(locale: str) -> str:
    return LOCALE_COUNTRIES.get(locale, "US")


def build_engine_server(app: AppConfig, locale: str):
    """In-process MCP server bound to one app+locale."""
    country = country_for(locale)
    applyra = ApplyraClient.for_app(app)
    af = AppfiguresClient.for_app(app)

    @tool(
        "inspect_keyword",
        "Keyword opportunity in THIS locale: difficulty (0-100), traffic (0-100), "
        "KEI. Lower difficulty at similar traffic = better. Pass just the keyword.",
        {"keyword": str},
    )
    async def inspect_keyword(args):
        d = await anyio.to_thread.run_sync(
            functools.partial(applyra.inspect, args["keyword"], country, locale)
        )
        return {"content": [{"type": "text", "text": json.dumps(d, ensure_ascii=False)}]}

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
        "Keywords this app already ranks for in this locale's country (top by "
        "importance, with position/popularity/delta). No arguments.",
        {},
    )
    async def appfigures_ranked(args):
        terms = (await anyio.to_thread.run_sync(af.ranked_terms, country))[:APPFIGURES_TOP]
        rows = [
            {"term": t.term, "pos": t.position, "pop": t.popularity, "delta": t.delta}
            for t in terms
        ]
        return {"content": [{"type": "text", "text": json.dumps(rows, ensure_ascii=False)}]}

    return create_sdk_mcp_server(
        name="engine", version="0.1.0",
        tools=[inspect_keyword, autocomplete, appfigures_ranked],
    )
