"""Deterministic proposal policy around the LLM's semantic judgment."""

from __future__ import annotations

from aso.engine.indexing import analyze_keywords, split_field, stem_key
from aso.engine.protection import KeywordEvidence


def ensure_ranked_current_candidates(
    *,
    locale: str,
    current_keyword_field: str,
    proposed_title: str,
    proposed_subtitle: str,
    candidates: list[str],
    evidence: list[KeywordEvidence],
) -> list[str]:
    """Put ranked current ASC terms ahead of new candidates unless text covers them.

    The LLM still chooses new opportunities and positioning. Code only prevents a
    known ranked term from being accidentally pushed out by char packing.
    """
    ranked = {
        stem_key(locale, item.term)
        for item in evidence
        if item.term and item.rank is not None
    }
    protected: list[str] = []
    for term in split_field(current_keyword_field):
        if stem_key(locale, term) not in ranked:
            continue
        if term in analyze_keywords(
            locale, proposed_title, proposed_subtitle, term
        ).overlaps_title_subtitle:
            continue
        protected.append(term)
    return _ordered_unique(locale, [*protected, *candidates])


def _ordered_unique(locale: str, values: list[str]) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for value in values:
        term = str(value or "").strip()
        if not term:
            continue
        key = stem_key(locale, term)
        if key in seen:
            continue
        seen.add(key)
        out.append(term)
    return out
