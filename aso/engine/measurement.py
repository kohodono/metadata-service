"""Measurement planning for ASO metadata rotations."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date, timedelta

from aso.engine.indexing import split_field, stem_key
from aso.engine.protection import KeywordEvidence


OBSERVATION_DAYS = 14


@dataclass
class MeasurementTerm:
    term: str
    role: str
    retained: bool
    sources: list[str] = field(default_factory=list)
    scopes: list[str] = field(default_factory=list)
    rank: int | None = None
    kei: float | None = None
    traffic: int | None = None
    difficulty: int | None = None
    delta: int | None = None
    popularity: int | None = None

    def as_json(self) -> dict:
        return asdict(self)


@dataclass
class MeasurementPlan:
    captured_on: str
    earliest_check_on: str
    recommended_check_on: str
    observation_days: int
    primary_metrics: list[str]
    secondary_metrics: list[str]
    terms: list[MeasurementTerm]
    source_errors: list[str] = field(default_factory=list)

    def as_json(self) -> dict:
        return {
            "captured_on": self.captured_on,
            "earliest_check_on": self.earliest_check_on,
            "recommended_check_on": self.recommended_check_on,
            "observation_days": self.observation_days,
            "primary_metrics": self.primary_metrics,
            "secondary_metrics": self.secondary_metrics,
            "terms": [t.as_json() for t in self.terms],
            "source_errors": self.source_errors,
        }


def build_measurement_plan(
    *,
    locale: str,
    current_keyword_field: str,
    proposed_keyword_field: str,
    evidence: list[KeywordEvidence],
    captured_on: date | None = None,
    observation_days: int = OBSERVATION_DAYS,
    source_errors: list[str] | None = None,
) -> MeasurementPlan:
    captured = captured_on or date.today()
    current_terms = split_field(current_keyword_field)
    proposed_terms = split_field(proposed_keyword_field)
    current_keys = {stem_key(locale, term): term for term in current_terms}
    proposed_keys = {stem_key(locale, term): term for term in proposed_terms}
    evidence_by_key = _evidence_by_key(locale, evidence)

    terms: list[MeasurementTerm] = []
    for key, term in current_keys.items():
        role = "retained" if key in proposed_keys else "removed"
        terms.append(_measurement_term(term, role, retained=key in proposed_keys, evidence=evidence_by_key.get(key, [])))
    for key, term in proposed_keys.items():
        if key not in current_keys:
            terms.append(_measurement_term(term, "added", retained=True, evidence=evidence_by_key.get(key, [])))

    return MeasurementPlan(
        captured_on=captured.isoformat(),
        earliest_check_on=(captured + timedelta(days=7)).isoformat(),
        recommended_check_on=(captured + timedelta(days=observation_days)).isoformat(),
        observation_days=observation_days,
        primary_metrics=["rank_delta", "visibility_delta"],
        secondary_metrics=["impressions", "product_page_views", "downloads", "installs", "product_page_conversion"],
        terms=terms,
        source_errors=source_errors or [],
    )


def compare_measurement_terms(before: list[dict], after: list[dict]) -> list[dict]:
    """Compare rank snapshots by term. Lower rank is better."""
    after_by_term = {row.get("term"): row for row in after}
    out: list[dict] = []
    for row in before:
        term = row.get("term")
        after_row = after_by_term.get(term, {})
        before_rank = row.get("rank")
        after_rank = after_row.get("rank")
        rank_delta = None
        if before_rank is not None and after_rank is not None:
            rank_delta = before_rank - after_rank
        out.append(
            {
                "term": term,
                "role": row.get("role"),
                "before_rank": before_rank,
                "after_rank": after_rank,
                "rank_delta": rank_delta,
                "before_kei": row.get("kei"),
                "after_kei": after_row.get("kei"),
            }
        )
    return out


def snapshot_terms(locale: str, baseline_terms: list[dict], evidence: list[KeywordEvidence]) -> list[dict]:
    evidence_by_key = _evidence_by_key(locale, evidence)
    out: list[dict] = []
    for row in baseline_terms:
        term = row.get("term") or ""
        role = row.get("role") or "tracked"
        retained = bool(row.get("retained", True))
        out.append(_measurement_term(term, role, retained, evidence_by_key.get(stem_key(locale, term), [])).as_json())
    return out


def _measurement_term(term: str, role: str, retained: bool, evidence: list[KeywordEvidence]) -> MeasurementTerm:
    sources = sorted({e.source for e in evidence})
    scopes = sorted({e.scope for e in evidence})
    ranks = [e.rank for e in evidence if e.rank is not None]
    keis = [e.kei for e in evidence if e.kei is not None]
    traffics = [e.traffic for e in evidence if e.traffic is not None]
    difficulties = [e.difficulty for e in evidence if e.difficulty is not None]
    deltas = [e.delta for e in evidence if e.delta is not None]
    popularities = [e.popularity for e in evidence if e.popularity is not None]
    return MeasurementTerm(
        term=term,
        role=role,
        retained=retained,
        sources=sources,
        scopes=scopes,
        rank=min(ranks) if ranks else None,
        kei=max(keis) if keis else None,
        traffic=max(traffics) if traffics else None,
        difficulty=min(difficulties) if difficulties else None,
        delta=max(deltas) if deltas else None,
        popularity=max(popularities) if popularities else None,
    )


def _evidence_by_key(locale: str, evidence: list[KeywordEvidence]) -> dict[str, list[KeywordEvidence]]:
    out: dict[str, list[KeywordEvidence]] = {}
    for item in evidence:
        if item.term:
            out.setdefault(stem_key(locale, item.term), []).append(item)
    return out
