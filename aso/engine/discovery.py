"""Build a broader keyword candidate universe for one locale.

This layer is deterministic orchestration around research APIs: it expands a
small set of honest feature/head-term seeds through Applyra inspect-related,
autocomplete, and niche analysis, then inspect-scores the most promising of the
*new* expansion terms — so they compete on real difficulty/traffic/KEI instead
of sinking below the seeds as bare strings — and returns a compact scored list
for the agent to judge.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from typing import Iterable, Protocol

from aso.engine.features import FeatureInventory


class KeywordResearchClient(Protocol):
    def inspect(self, keyword: str, country: str, lang: str, store: str = "ITUNES") -> dict: ...

    def autocomplete(
        self, prefix: str, country: str, lang: str, store: str = "ITUNES", limit: int = 15
    ) -> list[str]: ...

    def niche_analysis(
        self, topic: str, country: str, lang: str, store: str = "ITUNES", limit: int = 20
    ) -> list[dict]: ...


@dataclass
class DiscoveredKeyword:
    term: str
    sources: set[str] = field(default_factory=set)
    seed: str | None = None
    difficulty: float | None = None
    traffic: float | None = None
    kei: float | None = None
    kei_level: str | None = None

    def as_json(self) -> dict:
        return {
            "term": self.term,
            "sources": sorted(self.sources),
            "seed": self.seed,
            "difficulty": self.difficulty,
            "traffic": self.traffic,
            "kei": self.kei,
            "kei_level": self.kei_level,
        }


@dataclass
class DiscoveryReport:
    seeds: list[str]
    candidates: list[DiscoveredKeyword]
    source_errors: list[str] = field(default_factory=list)

    def as_json(self) -> dict:
        return {
            "seeds": self.seeds,
            "candidates": [c.as_json() for c in self.candidates],
            "source_errors": self.source_errors,
        }


def build_seed_terms(
    *,
    locale: str,
    current: dict | None,
    features: FeatureInventory,
    requested: Iterable[str] | None = None,
    max_seeds: int = 8,
) -> list[str]:
    """Seed discovery from current indexed metadata + honest feature heads.

    The agent may pass locale-native seeds via `requested`; deterministic seeds
    are just a floor so new/empty locales still get a useful candidate universe.
    """
    # Keep explicit exploration, current ASC metadata, and product positioning
    # represented independently. Previously 5-6 agent seeds could consume the
    # whole cap and silently crowd the actual App Store keywords out.
    current = current or {}
    groups = [
        _clean_terms(requested or [])[:3],
        _split_keywords(current.get("keywords") or "")[:3],
        _title_like_terms(current.get("name") or "")[:1]
        + _title_like_terms(current.get("subtitle") or "")[:1],
        list(features.seed_hints),
    ]
    out: list[str] = []
    seen: set[str] = set()
    # One round-robin pass keeps every available source represented before any
    # source gets a second slot, then continue until the bounded cap is filled.
    while len(out) < max_seeds and any(groups):
        progressed = False
        for group in groups:
            while group:
                term = _clean_term(group.pop(0))
                key = _term_key(term)
                if term and key not in seen:
                    seen.add(key)
                    out.append(term)
                    progressed = True
                    break
            if len(out) >= max_seeds:
                break
        if not progressed:
            break
    return out


def discover_candidates(
    *,
    applyra: KeywordResearchClient,
    country: str,
    lang: str,
    locale: str,
    current: dict | None,
    features: FeatureInventory,
    seeds: Iterable[str] | None = None,
    max_seeds: int = 8,
    max_niche_seeds: int = 1,
    max_enrich: int = 12,
    max_candidates: int = 24,
) -> DiscoveryReport:
    seed_terms = build_seed_terms(
        locale=locale,
        current=current,
        features=features,
        requested=seeds,
        max_seeds=max_seeds,
    )
    candidates: dict[str, DiscoveredKeyword] = {}
    errors: list[str] = []

    def add(term: str, source: str, seed: str | None = None, scores: dict | None = None) -> None:
        cleaned = _clean_term(term)
        if not cleaned:
            return
        key = _term_key(cleaned)
        item = candidates.setdefault(key, DiscoveredKeyword(term=cleaned, seed=seed))
        item.sources.add(source)
        if seed and not item.seed:
            item.seed = seed
        if scores:
            _merge_scores(item, scores)

    for seed in seed_terms:
        add(seed, "seed", seed=seed)
        try:
            inspected = applyra.inspect(seed, country, lang)
            add(seed, "inspect", seed=seed, scores=inspected)
            for related in inspected.get("related") or []:
                add(related, "inspect_related", seed=seed)
        except Exception as e:
            errors.append(f"inspect failed for {seed}: {e}")

        for prefix in _prefixes(seed):
            try:
                for suggestion in applyra.autocomplete(prefix, country, lang, limit=10):
                    add(suggestion, "autocomplete", seed=seed)
            except Exception as e:
                errors.append(f"autocomplete failed for {prefix}: {e}")

    for seed in seed_terms[:max_niche_seeds]:
        try:
            for row in applyra.niche_analysis(seed, country, lang, limit=12):
                term = _row_term(row)
                if term:
                    add(term, "niche_analysis", seed=seed, scores=_row_scores(row))
        except Exception as e:
            errors.append(f"niche_analysis failed for {seed}: {e}")

    _enrich_unscored(
        candidates,
        applyra=applyra,
        country=country,
        lang=lang,
        max_enrich=max_enrich,
        errors=errors,
    )

    scored = sorted(candidates.values(), key=_candidate_sort_key)
    return DiscoveryReport(seeds=seed_terms, candidates=scored[:max_candidates], source_errors=errors)


def _enrich_unscored(
    candidates: dict[str, DiscoveredKeyword],
    *,
    applyra: KeywordResearchClient,
    country: str,
    lang: str,
    max_enrich: int,
    errors: list[str],
) -> None:
    """Inspect-score the most promising *unscored* discovery terms.

    Seeds and niche rows arrive with difficulty/traffic/KEI, but the actual
    discovery — inspect-`related` and `autocomplete` terms — arrives as bare
    strings. Since the final list is sorted by KEI and truncated, unscored terms
    sink and get cut before the agent ever sees them, biasing discovery back
    toward the seeds we already had. Here we spend a bounded number of inspect
    calls on the strongest unscored candidates (those corroborated by the most
    sources) so a genuinely high-KEI new term can rise on its own data.
    """
    if max_enrich <= 0:
        return
    unscored = [
        c for c in candidates.values() if c.kei is None and c.traffic is None and c.difficulty is None
    ]
    # Terms surfaced by more sources (e.g. both related and autocomplete) are the
    # safer bet for our limited inspect budget; stable tiebreak by term.
    unscored.sort(key=lambda c: (-len(c.sources), c.term.casefold()))
    for item in unscored[:max_enrich]:
        try:
            scores = applyra.inspect(item.term, country, lang)
        except Exception as e:
            errors.append(f"inspect (enrich) failed for {item.term}: {e}")
            continue
        _merge_scores(item, scores)
        item.sources.add("inspect_enrich")


def _merge_scores(item: DiscoveredKeyword, scores: dict) -> None:
    item.difficulty = _number(scores.get("difficulty"))
    item.traffic = _number(scores.get("traffic"))
    item.kei = _number(scores.get("kei"))
    item.kei_level = scores.get("kei_level")


def _candidate_sort_key(item: DiscoveredKeyword) -> tuple:
    score = item.kei if item.kei is not None else -1
    traffic = item.traffic if item.traffic is not None else -1
    source_bonus = len(item.sources)
    return (-score, -traffic, -source_bonus, item.term.casefold())


def _prefixes(seed: str) -> list[str]:
    parts = [p for p in re.split(r"\s+", seed.strip()) if len(p) >= 3]
    prefixes = [seed]
    prefixes.extend(parts[:2])
    return _dedupe_terms(prefixes)[:3]


def _split_keywords(value: str) -> list[str]:
    return [v.strip() for v in value.split(",") if v.strip()]


def _title_like_terms(value: str) -> list[str]:
    value = re.sub(r"[\|:/&·•]", " ", value)
    chunks = [c.strip() for c in re.split(r"\s{2,}|,", value) if c.strip()]
    if value.strip():
        chunks.append(value.strip())
    return chunks


def _clean_terms(values: Iterable[str]) -> list[str]:
    return [_clean_term(v) for v in values if _clean_term(v)]


def _clean_term(value: str) -> str:
    value = str(value or "").strip()
    value = re.sub(r"\s+", " ", value)
    return value.strip(" ,;")


def _dedupe_terms(values: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for value in values:
        term = _clean_term(value)
        key = _term_key(term)
        if not term or key in seen:
            continue
        seen.add(key)
        out.append(term)
    return out


def _term_key(value: str) -> str:
    folded = unicodedata.normalize("NFKD", value.casefold())
    folded = "".join(ch for ch in folded if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", folded).strip()


def _number(value) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _row_term(row: dict | str) -> str:
    if isinstance(row, str):
        return row
    if not isinstance(row, dict):
        return ""
    return str(row.get("keyword") or row.get("term") or row.get("query") or row.get("phrase") or "")


def _row_scores(row: dict | str) -> dict:
    if not isinstance(row, dict):
        return {}
    return {
        "difficulty": row.get("difficulty"),
        "traffic": row.get("traffic"),
        "kei": row.get("kei"),
        "kei_level": row.get("kei_level"),
    }
