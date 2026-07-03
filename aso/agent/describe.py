"""Per-locale describe step: generate an App Store *description* for a locale.

Unlike `propose` (title/subtitle/keywords, which Apple indexes for search), the
description is not search-indexed — so this is a single generation turn with no
research tools. The agent writes the body grounded in the honest feature
inventory and a structure exemplar; deterministic code then appends the legal
block (`aso/legal.py`) and runs the same off-limits honesty post-check used for
keywords.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

# Reuse the propose parser helpers; run via the active provider (Anthropic/OpenAI).
from aso.agent.propose import _as_bullets, _parse_json
from aso.agent.provider import get_provider
from aso.config import AppConfig
from aso.engine.features import FeatureInventory
from aso.legal import legal_block
from aso.markets import country_for

_PROMPT = (Path(__file__).parent / "prompts" / "describe.md").read_text()

DESCRIPTION_LIMIT = 4000  # App Store description hard cap (chars)


@dataclass
class Description:
    locale: str
    body: str  # the LLM-written body (no legal block)
    full: str  # body + appended legal block — what ships
    why: list[str] = field(default_factory=list)
    length: int = 0

    @property
    def within_limit(self) -> bool:
        return self.length <= DESCRIPTION_LIMIT


def build_description(locale: str, data: dict, features: FeatureInventory) -> Description:
    """Turn parsed agent JSON into a Description: append the legal block.

    Kept separate from `describe_locale` so it is unit-testable without the SDK.
    Honesty is the describe agent's job (grounded in the feature inventory); the
    description is not search-indexed, so there is no regex post-check here.
    """
    desc = data.get("description")
    if isinstance(desc, dict):
        body = str(desc.get("body", "")).strip()
        why = _as_bullets(desc.get("why"))
    else:
        body = str(desc or "").strip()
        why = []

    block = legal_block(locale)
    full = (body.rstrip() + "\n\n" + block) if body else block
    return Description(locale=locale, body=body, full=full, why=why, length=len(full))


def _siblings_block(siblings: dict[str, dict]) -> str:
    rows = []
    for loc, meta in siblings.items():
        desc = (meta or {}).get("description")
        if desc:
            rows.append(f"### {loc}\n{desc}")
    return "\n\n".join(rows) or "(none)"


def _user_prompt(
    locale: str,
    features: FeatureInventory,
    exemplar: str,
    proposed: dict,
    siblings: dict[str, dict],
) -> str:
    kw = proposed.get("keywords") or ""
    return (
        f"Locale: {locale}  (storefront country: {country_for(locale)})\n\n"
        f"{features.as_prompt_block()}\n\n"
        f"## Chosen positioning for this locale (from the keyword step — echo it naturally)\n"
        f"- title: {proposed.get('title')!r}\n"
        f"- subtitle: {proposed.get('subtitle')!r}\n"
        f"- keyword candidates: {kw}\n\n"
        f"## Structure & style exemplar (en-US live description — follow its SHAPE, do NOT translate it)\n"
        f"{exemplar or '(none — use the 4-part structure from the system prompt)'}\n\n"
        f"## Same-language sibling descriptions (differentiate value; for zh-Hant transcreate from zh-Hans)\n"
        f"{_siblings_block(siblings)}\n\n"
        f"Write the {locale} description now. Transcreate — do not translate literally. "
        f"Do NOT include the Terms/Privacy block or any URL. Finish with the JSON block."
    )


async def describe_locale(
    app: AppConfig,
    locale: str,
    current: dict,
    features: FeatureInventory,
    *,
    siblings: dict[str, dict],
    exemplar: str,
    proposed: dict,
    model: str | None = None,
) -> Description:
    result = await get_provider(app).run(
        system_prompt=_PROMPT,
        user_prompt=_user_prompt(locale, features, exemplar, proposed, siblings),
        tools=[],  # no research tools — description isn't search-indexed
        model=model,
        max_turns=2,
        label=f"describe:{locale}",
    )

    try:
        data = _parse_json(result.final_text)
    except Exception as e:
        raise ValueError(f"description JSON parse failed: {e} | raw: {result.final_text[-400:]!r}") from e

    return build_description(locale, data, features)
