"""Independent honesty + positioning auditor.

A SEPARATE agent (not the proposer) reviews a locale's proposed title/subtitle/
keywords against the app's honest feature inventory, field by field:
- title/subtitle: STRICT — only honest positioning (core category + shipped
  features); flag any term claiming a capability the app lacks (e.g. currency
  *exchange*/обмен as a service, transfer, trading, crypto). Hard blocker.
- keyword field: WIDER — broad high-traffic search terms are fine as long as they
  don't claim an absent feature CLASS. Review-required, not a hard block.

No source tools: the inventory is the ground truth, passed in the prompt.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path

from aso.agent.propose import _parse_json
from aso.agent.provider import get_provider
from aso.config import AppConfig
from aso.engine.features import FeatureInventory

log = logging.getLogger("aso.audit")

_PROMPT = (Path(__file__).parent / "prompts" / "audit.md").read_text()


def _field(r: dict) -> str:
    return str(r.get("field") or "").strip().lower()


def _fmt(r: dict) -> str:
    term, reason = str(r.get("term") or "").strip(), str(r.get("reason") or "").strip()
    return f"{term} — {reason}" if (term and reason) else (term or reason)


def _dedup(items: list[str]) -> list[str]:
    seen, out = set(), []
    for x in items:
        if x and x not in seen:
            seen.add(x)
            out.append(x)
    return out


@dataclass
class AuditReport:
    title_issues: list[str] = field(default_factory=list)    # overclaims in title/subtitle (hard)
    keyword_issues: list[str] = field(default_factory=list)  # dishonest keywords (review)
    rejected: list[dict] = field(default_factory=list)       # {term, field, reason}
    notes: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.hard_blockers and not self.review_required

    @property
    def hard_blockers(self) -> list[str]:
        # Title/subtitle overclaims are hard. Prefer the detailed `rejected` list
        # (the agent reliably fills it with a `field`); fall back to title_issues.
        rej = [_fmt(r) for r in self.rejected if _field(r) in ("title", "subtitle")]
        items = rej or list(self.title_issues)
        return [f"title/subtitle overclaim: {x}" for x in _dedup(items)]

    @property
    def review_required(self) -> list[str]:
        rej = [_fmt(r) for r in self.rejected if _field(r) not in ("title", "subtitle")]
        items = rej or list(self.keyword_issues)
        return [f"keyword honesty: {x}" for x in _dedup(items)]

    def as_json(self) -> dict:
        return {
            "title_issues": self.title_issues,
            "keyword_issues": self.keyword_issues,
            "rejected": self.rejected,
            "notes": self.notes,
        }


def build_audit_report(data: dict) -> AuditReport:
    """Pure: parse auditor JSON into an AuditReport (offline-testable)."""
    data = data or {}

    def _strs(key: str) -> list[str]:
        v = data.get(key)
        if isinstance(v, list):
            return [str(x).strip() for x in v if str(x).strip()]
        return [str(v).strip()] if v else []

    rejected = []
    for r in data.get("rejected") or []:
        if isinstance(r, dict) and (r.get("term") or "").strip():
            rejected.append({
                "term": str(r.get("term")).strip(),
                "field": str(r.get("field") or "").strip(),
                "reason": str(r.get("reason") or "").strip(),
            })
    return AuditReport(
        title_issues=_strs("title_issues"),
        keyword_issues=_strs("keyword_issues"),
        rejected=rejected,
        notes=_strs("notes"),
    )


def _user_prompt(locale: str, inventory: FeatureInventory, proposed: dict) -> str:
    return (
        f"Locale: {locale}\n\n"
        f"{inventory.as_prompt_block()}\n\n"
        f"## Proposed metadata to audit (in {locale}'s language)\n"
        f"- title: {proposed.get('title')!r}\n"
        f"- subtitle: {proposed.get('subtitle')!r}\n"
        f"- keyword field: {proposed.get('keywords')!r}\n\n"
        f"Audit it field by field per the rules. Finish with the JSON block."
    )


async def audit_locale(
    app: AppConfig,
    locale: str,
    inventory: FeatureInventory,
    proposed: dict,
    model: str | None = None,
) -> AuditReport:
    result = await get_provider(app).run(
        system_prompt=_PROMPT,
        user_prompt=_user_prompt(locale, inventory, proposed),
        tools=[],  # ground truth is the inventory in the prompt; no tools
        model=model,
        max_turns=2,
        label=f"audit:{locale}",
    )
    try:
        data = _parse_json(result.final_text)
    except Exception as e:
        raise ValueError(f"audit JSON parse failed: {e} | raw: {result.final_text[-400:]!r}") from e
    return build_audit_report(data)
