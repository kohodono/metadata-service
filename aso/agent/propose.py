"""Per-locale propose step: an agent session that researches and proposes, with
its reasoning captured. The agent decides; engine code (caller) enforces.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    TextBlock,
    ThinkingBlock,
    ToolUseBlock,
    query,
)

from aso.agent.tools import build_engine_server, country_for
from aso.config import AppConfig
from aso.engine.features import FeatureInventory

_PROMPT = (Path(__file__).parent / "prompts" / "propose.md").read_text()

# All research is via in-process engine tools (Applyra REST, trimmed). No external
# Applyra MCP server — its raw payloads were the token hog.
_ALLOWED = [
    "mcp__engine__inspect_keyword",
    "mcp__engine__autocomplete",
    "mcp__engine__appfigures_ranked",
]


@dataclass
class Proposal:
    locale: str
    title: str
    subtitle: str
    keyword_candidates: list[str]
    title_why: list[str] = field(default_factory=list)
    subtitle_why: list[str] = field(default_factory=list)
    keywords_why: list[str] = field(default_factory=list)
    rejected_offlimits: list[str] = field(default_factory=list)
    reasoning_trace: list[str] = field(default_factory=list)
    raw_text: str = ""


def _user_prompt(locale: str, current: dict, features: FeatureInventory) -> str:
    return (
        f"Locale: {locale}  (storefront country: {country_for(locale)})\n\n"
        f"## Current live metadata\n"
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

    trace: list[str] = []
    final_text = ""
    async for msg in query(prompt=_user_prompt(locale, current, features), options=options):
        if isinstance(msg, AssistantMessage):
            for block in msg.content:
                if isinstance(block, ThinkingBlock):
                    trace.append("THINK: " + block.thinking.strip())
                elif isinstance(block, ToolUseBlock):
                    trace.append(f"TOOL: {block.name} {json.dumps(block.input, ensure_ascii=False)}")
                elif isinstance(block, TextBlock):
                    final_text = block.text  # keep the last text block (contains JSON)

    try:
        data = _parse_json(final_text)
    except Exception as e:  # surface the raw output so a parse break is debuggable
        raise ValueError(f"JSON parse failed: {e} | raw: {final_text[-400:]!r}") from e

    def _field(key: str) -> tuple[str, list[str]]:
        """Support per-field {value, why[]} schema and fall back to flat strings."""
        v = data.get(key)
        if isinstance(v, dict):
            return str(v.get("value", "")).strip(), _as_bullets(v.get("why"))
        return str(v or "").strip(), []

    title, title_why = _field("title")
    subtitle, subtitle_why = _field("subtitle")
    kw = data.get("keywords")
    if isinstance(kw, dict):
        candidates = [k.strip() for k in kw.get("candidates", []) if k.strip()]
        keywords_why = _as_bullets(kw.get("why"))
    else:  # legacy flat schema
        candidates = [k.strip() for k in data.get("keyword_candidates", []) if k.strip()]
        keywords_why = _as_bullets(data.get("rationale"))

    return Proposal(
        locale=locale,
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
