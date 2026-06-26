"""Same-language storefront clustering + leak detection.

Apple serves a localization by matching the device's *language variant* within
the account's storefront. When an app ships multiple variants of one language
(en-US + en-CA, es-ES + es-MX, ...), a user whose device resolves to one variant
sees that variant *regardless of storefront*. So niche copy in one variant
(en-CA "CAD & USD Converter") leaks to that whole language's users elsewhere.

Cross-locale dedup and leak detection therefore operate **within a language
cluster only** — different languages are expected to reuse concepts.
"""

from __future__ import annotations

from dataclasses import dataclass

from aso.engine.indexing import _stem_word, _stemmer, _words, is_substring_indexed, lang_of


def language_clusters(locales: list[str]) -> dict[str, list[str]]:
    """Group locales by language; return only languages with >1 variant (the
    ones where leak/divergence matters)."""
    by_lang: dict[str, list[str]] = {}
    for loc in locales:
        by_lang.setdefault(lang_of(loc), []).append(loc)
    return {lang: locs for lang, locs in by_lang.items() if len(locs) > 1}


def _titlesub_terms(locale: str, title: str, subtitle: str) -> set[str]:
    blob = f"{title or ''} {subtitle or ''}"
    if is_substring_indexed(locale):
        # crude: split spaceless (CJK/Thai) title/subtitle on separators into comparable units
        for sep in ("·", "・", "/", ",", "，", " "):
            blob = blob.replace(sep, "\n")
        return {t.strip() for t in blob.split("\n") if t.strip()}
    st = _stemmer(locale)
    return {_stem_word(st, w) for w in _words(blob) if len(w) >= 2}


@dataclass
class Divergence:
    locale: str
    unique_terms: list[str]  # title/subtitle terms this variant has that its siblings don't


def cluster_divergence(
    cluster: list[str], metadata: dict[str, dict]
) -> list[Divergence]:
    """For each locale in a same-language cluster, the title/subtitle terms unique
    to it vs its siblings. Non-empty unique terms = a framing that will leak to
    that language's users in other storefronts — surface for review.
    """
    terms = {
        loc: _titlesub_terms(loc, metadata.get(loc, {}).get("name", ""), metadata.get(loc, {}).get("subtitle", ""))
        for loc in cluster
    }
    out: list[Divergence] = []
    for loc in cluster:
        siblings: set[str] = set()
        for other in cluster:
            if other != loc:
                siblings |= terms[other]
        unique = sorted(terms[loc] - siblings)
        out.append(Divergence(locale=loc, unique_terms=unique))
    return out


def leak_warnings(locales: list[str], metadata: dict[str, dict]) -> list[str]:
    """Human-readable warnings: variants whose headline framing diverges from the
    rest of their language cluster (candidate leaks)."""
    warnings: list[str] = []
    for lang, cluster in language_clusters(locales).items():
        for d in cluster_divergence(cluster, metadata):
            if d.unique_terms:
                warnings.append(
                    f"[{lang}] {d.locale} title/subtitle diverges on: "
                    f"{', '.join(d.unique_terms)} — leaks to {lang} users in other storefronts"
                )
    return warnings
