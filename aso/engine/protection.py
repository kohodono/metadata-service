"""Protected current-keyword logic for ASO rotation proposals."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

from aso.engine.indexing import analyze_keywords, split_field, stem_key

@dataclass
class KeywordEvidence:
    term: str
    source: str
    scope: str = "locale_exact"
    rank: int | None = None
    kei: float | None = None
    traffic: int | None = None
    difficulty: int | None = None
    delta: int | None = None
    popularity: int | None = None


@dataclass
class ProtectedKeyword:
    term: str
    protected: bool
    retained: bool
    sources: list[str] = field(default_factory=list)
    scopes: list[str] = field(default_factory=list)
    reasons: list[str] = field(default_factory=list)
    rank: int | None = None
    kei: float | None = None
    traffic: int | None = None
    difficulty: int | None = None
    delta: int | None = None
    popularity: int | None = None

    def as_json(self) -> dict:
        return asdict(self)


@dataclass
class ProtectionReport:
    current_keywords: list[str]
    protected_keywords: list[ProtectedKeyword] = field(default_factory=list)
    removed_current: list[ProtectedKeyword] = field(default_factory=list)
    removed_protected: list[ProtectedKeyword] = field(default_factory=list)
    source_errors: list[str] = field(default_factory=list)

    @property
    def review_required(self) -> bool:
        return bool(self.issues())

    def issues(self) -> list[str]:
        out: list[str] = []
        if self.removed_protected:
            terms = ", ".join(k.term for k in self.removed_protected)
            out.append(f"protected current keywords removed: {terms}")
        # A removal is evidence-backed when the term has an observed rank (then it
        # is protected and flagged above) or a measured KEI showing we evaluated
        # it. Only removals of terms we know nothing about require review.
        evidence_missing = [k.term for k in self.removed_current if not k.protected and k.kei is None]
        if evidence_missing:
            out.append("current keywords removed without rank/KEI evidence: " + ", ".join(evidence_missing))
        return out

    def as_json(self) -> dict:
        return {
            "review_required": self.review_required,
            "current_keywords": self.current_keywords,
            "protected_keywords": [k.as_json() for k in self.protected_keywords],
            "removed_current": [k.as_json() for k in self.removed_current],
            "removed_protected": [k.as_json() for k in self.removed_protected],
            "source_errors": self.source_errors,
        }


def evaluate_protection(
    *,
    locale: str,
    current_keyword_field: str,
    proposed_title: str,
    proposed_subtitle: str,
    proposed_keyword_field: str,
    evidence: list[KeywordEvidence],
    source_errors: list[str] | None = None,
) -> ProtectionReport:
    current = split_field(current_keyword_field)
    proposed_keys = {stem_key(locale, kw) for kw in split_field(proposed_keyword_field)}
    evidence_by_key = _merge_evidence(locale, evidence)

    protected: list[ProtectedKeyword] = []
    removed_current: list[ProtectedKeyword] = []
    removed_protected: list[ProtectedKeyword] = []

    for term in current:
        key = stem_key(locale, term)
        kw = _protected_keyword(
            term=term,
            retained=key in proposed_keys or _covered_by_title_subtitle(locale, term, proposed_title, proposed_subtitle),
            evidence=evidence_by_key.get(key, []),
        )
        if kw.protected:
            protected.append(kw)
        if not kw.retained:
            removed_current.append(kw)
            if kw.protected:
                removed_protected.append(kw)

    return ProtectionReport(
        current_keywords=current,
        protected_keywords=protected,
        removed_current=removed_current,
        removed_protected=removed_protected,
        source_errors=source_errors or [],
    )


def _merge_evidence(locale: str, evidence: list[KeywordEvidence]) -> dict[str, list[KeywordEvidence]]:
    out: dict[str, list[KeywordEvidence]] = {}
    for item in evidence:
        if not item.term:
            continue
        out.setdefault(stem_key(locale, item.term), []).append(item)
    return out


def _protected_keyword(term: str, retained: bool, evidence: list[KeywordEvidence]) -> ProtectedKeyword:
    sources = sorted({e.source for e in evidence})
    scopes = sorted({e.scope for e in evidence})
    ranks = [e.rank for e in evidence if e.rank is not None]
    keis = [e.kei for e in evidence if e.kei is not None]
    traffics = [e.traffic for e in evidence if e.traffic is not None]
    difficulties = [e.difficulty for e in evidence if e.difficulty is not None]
    deltas = [e.delta for e in evidence if e.delta is not None]
    popularities = [e.popularity for e in evidence if e.popularity is not None]

    reasons: list[str] = []
    if ranks:
        reasons.append(f"ranked keyword, best rank {min(ranks)}")
    # KEI is an opportunity score (popularity / difficulty), not evidence that
    # this app performs for the term. Only an observed rank makes a current ASC
    # keyword a protected winner. Unranked tracked terms remain visible below.
    if not ranks and keis:
        reasons.append(f"unranked opportunity KEI {max(keis):.2f}")

    return ProtectedKeyword(
        term=term,
        protected=bool(ranks),
        retained=retained,
        sources=sources or ["asc_current"],
        scopes=scopes or ["current_metadata"],
        reasons=reasons or ["current ASC keyword, no observed rank"],
        rank=min(ranks) if ranks else None,
        kei=max(keis) if keis else None,
        traffic=max(traffics) if traffics else None,
        difficulty=min(difficulties) if difficulties else None,
        delta=max(deltas) if deltas else None,
        popularity=max(popularities) if popularities else None,
    )


def _covered_by_title_subtitle(locale: str, term: str, title: str, subtitle: str) -> bool:
    return term in analyze_keywords(locale, title, subtitle, term).overlaps_title_subtitle
