"""Post-agent validation for proposed App Store metadata."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from aso.engine import budget
from aso.engine.indexing import KeywordAnalysis
from aso.engine.protection import ProtectionReport

if TYPE_CHECKING:  # avoid an engine -> agent import cycle; only needed for typing
    from aso.agent.audit import AuditReport


@dataclass
class ProposalValidation:
    hard_blockers: list[str] = field(default_factory=list)
    review_required: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    title_len: int = 0
    subtitle_len: int = 0
    keywords_len: int = 0

    @property
    def ok(self) -> bool:
        return not self.hard_blockers and not self.review_required

    @property
    def issues(self) -> list[str]:
        return [*self.hard_blockers, *self.review_required, *self.warnings]


def validate_proposal(
    *,
    locale: str,
    declared_locale: str | None = None,
    title: str,
    subtitle: str,
    keyword_candidates: list[str],
    keyword_field: str,
    keyword_analysis: KeywordAnalysis,
    protection: ProtectionReport | None = None,
    audit: "AuditReport | None" = None,
    is_initial_metadata: bool = False,
) -> ProposalValidation:
    hard_blockers = keyword_analysis.issues()
    review_required: list[str] = []
    warnings: list[str] = []
    title_len = len(title or "")
    subtitle_len = len(subtitle or "")
    keywords_len = len(keyword_field or "")

    if not declared_locale:
        hard_blockers.append("agent JSON missing locale")
    elif declared_locale != locale:
        hard_blockers.append(f"agent JSON locale mismatch: expected {locale}, got {declared_locale}")

    if not (title or "").strip():
        hard_blockers.append("title is required")
    if not (subtitle or "").strip():
        hard_blockers.append("subtitle is required")
    if not keyword_candidates:
        hard_blockers.append("keyword candidates are required")

    if not budget.within_title(title):
        hard_blockers.append(f"title {title_len}/{budget.TITLE_LIMIT} chars — over limit")
    if not budget.within_subtitle(subtitle):
        hard_blockers.append(f"subtitle {subtitle_len}/{budget.SUBTITLE_LIMIT} chars — over limit")

    if not (keyword_field or "").strip():
        if is_initial_metadata:
            hard_blockers.append("initial metadata requires a non-empty packed keyword field")
        else:
            warnings.append("packed keyword field is empty")

    # Honesty is judged by the independent auditor agent (aso/agent/audit.py), not regex.
    # Title/subtitle overclaims are hard blockers; keyword honesty issues are review-required.
    if audit is not None:
        hard_blockers.extend(audit.hard_blockers)
        review_required.extend(audit.review_required)
    if protection:
        review_required.extend(protection.issues())

    return ProposalValidation(
        hard_blockers=hard_blockers,
        review_required=review_required,
        warnings=warnings,
        title_len=title_len,
        subtitle_len=subtitle_len,
        keywords_len=keywords_len,
    )
