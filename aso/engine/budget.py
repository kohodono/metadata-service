"""Character budgeting for the keyword field, title, and subtitle.

The keyword field caps at 100 chars including commas (spaces count too). Given a
priority-ordered candidate list, pack the highest-priority feature-honest terms
that fit, after removing title/subtitle overlaps and stem-duplicates.
"""

from __future__ import annotations

from dataclasses import dataclass

from aso.engine.indexing import (
    KEYWORD_LIMIT,
    SUBTITLE_LIMIT,
    TITLE_LIMIT,
    dedupe,
)


@dataclass
class PackResult:
    field: str
    used: list[str]
    dropped: list[str]
    length: int

    @property
    def within_limit(self) -> bool:
        return self.length <= KEYWORD_LIMIT


def pack_keywords(
    locale: str,
    ranked_candidates: list[str],
    title: str,
    subtitle: str,
    limit: int = KEYWORD_LIMIT,
) -> PackResult:
    """Greedy best-fit: dedupe against title/subtitle and each other, then add
    candidates in priority order, skipping any that would overflow (a shorter
    lower-priority term can still slot into remaining space)."""
    candidates = dedupe(locale, ranked_candidates, title, subtitle)
    used: list[str] = []
    dropped: list[str] = []
    length = 0
    for kw in candidates:
        extra = len(kw) + (1 if used else 0)  # comma joiner
        if length + extra <= limit:
            used.append(kw)
            length += extra
        else:
            dropped.append(kw)
    return PackResult(field=",".join(used), used=used, dropped=dropped, length=length)


def within_title(title: str) -> bool:
    return len(title or "") <= TITLE_LIMIT


def within_subtitle(subtitle: str) -> bool:
    return len(subtitle or "") <= SUBTITLE_LIMIT
