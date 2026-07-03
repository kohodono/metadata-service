"""Per-locale propose step: an agent session that researches and proposes, with
its reasoning captured. The agent decides; engine code (caller) enforces.

Provider-agnostic: the agent runs via `aso.agent.provider.get_provider(app)`
(Anthropic subscription by default, OpenAI when ASO_LLM_PROVIDER=openai).
"""

from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass, field
from pathlib import Path

from aso.agent.provider import get_provider
from aso.agent.tools import ResearchSession, build_engine_tools, build_research_session
from aso.config import AppConfig
from aso.engine.features import FeatureInventory
from aso.markets import country_for

log = logging.getLogger("aso.propose")

_PROMPT = (Path(__file__).parent / "prompts" / "propose.md").read_text()
_REPAIR_PROMPT = (Path(__file__).parent / "prompts" / "repair.md").read_text()


@dataclass
class Proposal:
    locale: str
    declared_locale: str | None
    title: str
    subtitle: str
    keyword_candidates: list[str]
    title_why: list[str] = field(default_factory=list)
    subtitle_why: list[str] = field(default_factory=list)
    keywords_why: list[str] = field(default_factory=list)
    rejected_offlimits: list[str] = field(default_factory=list)
    reasoning_trace: list[str] = field(default_factory=list)
    raw_text: str = ""


def _user_prompt(
    locale: str, current: dict, features: FeatureInventory, asc_source: dict | None = None
) -> str:
    return (
        f"Locale: {locale}  (storefront country: {country_for(locale)})\n\n"
        f"## Current App Store Connect metadata — authoritative installed baseline\n"
        f"- ASC source: {json.dumps(asc_source or {}, ensure_ascii=False)}\n"
        f"- title: {current.get('name')!r}\n"
        f"- subtitle: {current.get('subtitle')!r}\n"
        f"- keywords: {current.get('keywords')!r}\n\n"
        f"{features.as_prompt_block()}\n\n"
        f"Research this locale and propose improved title/subtitle/keyword candidates. "
        f"Finish with the JSON block."
    )


def _parse_json(text: str) -> dict:
    m = re.search(r"```json\s*(\{.*?\})\s*```", text, re.DOTALL)
    if not m:
        m = re.search(r"(\{.*\})", text, re.DOTALL)
    if not m:
        raise ValueError("no JSON object in agent output")
    # strict=False tolerates literal control chars (e.g. newlines) inside strings.
    return json.loads(m.group(1), strict=False)


def _as_bullets(x) -> list[str]:
    if isinstance(x, list):
        return [str(i).strip() for i in x if str(i).strip()]
    if isinstance(x, str):
        parts = [p.strip().lstrip("-•").strip() for p in x.split("\n")]
        return [p for p in parts if p]
    return []


<<<<<<< HEAD
async def propose_locale(
    app: AppConfig,
    locale: str,
    current: dict,
    features: FeatureInventory,
    model: str | None = None,
) -> Proposal:
    options = ClaudeAgentOptions(
        mcp_servers={"engine": build_engine_server(app, locale)},
        allowed_tools=_ALLOWED,
        permission_mode="bypassPermissions",
        system_prompt=_PROMPT,
        # Research is meant to be one batched turn (parallel tool calls) + a write
        # turn; 8 is a hard ceiling that cuts the expensive quadratic-replay tail
        # without starving a well-behaved session. See "Method" in propose.md.
        max_turns=8,
        model=model,
    )
=======
def _clean_metadata_value(value) -> str:
    text = str(value or "").strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in ("'", '"'):
        text = text[1:-1].strip()
    return text
>>>>>>> e7a6cf6 (fixes, final proposition)


def _proposal_from_result(locale: str, final_text: str, trace: list[str]) -> Proposal:
    try:
        data = _parse_json(final_text)
    except Exception as e:
        raise ValueError(f"JSON parse failed: {e} | raw: {final_text[-400:]!r}") from e

    def _field(key: str) -> tuple[str, list[str]]:
        v = data.get(key)
        if isinstance(v, dict):
            return _clean_metadata_value(v.get("value", "")), _as_bullets(v.get("why"))
        return _clean_metadata_value(v), []

    title, title_why = _field("title")
    subtitle, subtitle_why = _field("subtitle")
    kw = data.get("keywords")
    if isinstance(kw, dict):
        candidates = [_clean_metadata_value(k) for k in kw.get("candidates", []) if _clean_metadata_value(k)]
        keywords_why = _as_bullets(kw.get("why"))
    else:
        candidates = [_clean_metadata_value(k) for k in data.get("keyword_candidates", []) if _clean_metadata_value(k)]
        keywords_why = _as_bullets(data.get("rationale"))

    return Proposal(
        locale=locale,
        declared_locale=_clean_metadata_value(data.get("locale")) or None,
        title=title,
        subtitle=subtitle,
        keyword_candidates=candidates,
        title_why=title_why,
        subtitle_why=subtitle_why,
        keywords_why=keywords_why,
        rejected_offlimits=data.get("rejected_offlimits", []),
        reasoning_trace=trace,
        raw_text=final_text,
    )


async def propose_locale(
    app: AppConfig,
    locale: str,
    current: dict,
    features: FeatureInventory,
    model: str | None = None,
    asc_source: dict | None = None,
    research_session: ResearchSession | None = None,
) -> Proposal:
    research_session = research_session or build_research_session(app, locale, current, features)
    tools = build_engine_tools(
        app, locale, current=current, features=features, session=research_session
    )
    result = await get_provider(app).run(
        system_prompt=_PROMPT,
        user_prompt=_user_prompt(locale, current, features, asc_source),
        tools=tools,
        model=model,
        max_turns=8,
        label=locale,
    )
    return _proposal_from_result(locale, result.final_text, result.trace)


async def repair_locale(
    app: AppConfig,
    locale: str,
    current: dict,
    features: FeatureInventory,
    proposal: Proposal,
    issues: list[str],
    research: dict,
    model: str | None = None,
    asc_source: dict | None = None,
) -> Proposal:
    original = {
        "locale": proposal.declared_locale or locale,
        "title": {"value": proposal.title, "why": proposal.title_why},
        "subtitle": {"value": proposal.subtitle, "why": proposal.subtitle_why},
        "keywords": {"candidates": proposal.keyword_candidates, "why": proposal.keywords_why},
        "rejected_offlimits": proposal.rejected_offlimits,
    }
    user_prompt = (
        f"Locale: {locale}\n\n"
        f"## Current App Store Connect metadata\n"
        f"Source: {json.dumps(asc_source or {}, ensure_ascii=False)}\n"
        f"{json.dumps(current, ensure_ascii=False, indent=2)}\n\n"
        f"## Research snapshot\n{json.dumps(research, ensure_ascii=False, indent=2)}\n\n"
        f"## Original proposal\n{json.dumps(original, ensure_ascii=False, indent=2)}\n\n"
        f"## Validation issues to fix\n- " + "\n- ".join(issues) + "\n\n"
        f"{features.as_prompt_block()}"
    )
    result = await get_provider(app).run(
        system_prompt=_REPAIR_PROMPT,
        user_prompt=user_prompt,
        tools=[],
        model=model,
        max_turns=3,
        label=f"{locale}-repair",
    )
    repaired = _proposal_from_result(
        locale, result.final_text, proposal.reasoning_trace + ["REPAIR"] + result.trace
    )
    return repaired
