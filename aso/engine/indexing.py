"""Apple's indexed surface, modelled as enforced code.

Apple indexes (and stems) the words in title + subtitle + keyword field, then
auto-combines individual keywords with title/subtitle words at query time. So:

  * A keyword whose stem already appears in title/subtitle is wasted.
  * Two keywords that stem to the same root (e.g. `divisa`/`divisas`) are
    redundant — Apple stems, so keep one.
  * A multi-word keyword ("exchange rate") wastes the space char unless one of
    its words isn't already indexed — Apple combines single keywords for you.

This module makes those rules deterministic, so the agent proposes and the code
enforces. Latin/Cyrillic locales are stemmed via Snowball; spaceless scripts
(CJK zh/ja/ko + Thai) have no stemmer, so dedup falls back to exact-token +
substring matching.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import snowballstemmer

TITLE_LIMIT = 30
SUBTITLE_LIMIT = 30
KEYWORD_LIMIT = 100  # chars incl. commas; spaces count too

# language-prefix -> Snowball stemmer name
_SNOWBALL = {
    "en": "english", "es": "spanish", "de": "german", "fr": "french",
    "pt": "portuguese", "ru": "russian", "it": "italian", "nl": "dutch",
    "sv": "swedish", "no": "norwegian", "da": "danish", "fi": "finnish",
    "tr": "turkish", "id": "indonesian",
}
# Scripts Apple indexes without whitespace tokenization: CJK has no spaces, and
# Thai writes words contiguously too. For these we have no useful stemmer, so
# dedup/overlap falls back to exact-token + substring matching (see stem_key /
# _title_sub_index) instead of word stemming.
_SUBSTRING_LANGS = {"zh", "ja", "ko", "th"}
_WORD_RE = re.compile(r"[^\W\d_]+", re.UNICODE)


def lang_of(locale: str) -> str:
    return locale.split("-")[0].lower()


def is_substring_indexed(locale: str) -> bool:
    return lang_of(locale) in _SUBSTRING_LANGS


def _stemmer(locale: str):
    name = _SNOWBALL.get(lang_of(locale))
    return snowballstemmer.stemmer(name) if name else None


def _words(text: str) -> list[str]:
    return _WORD_RE.findall((text or "").lower())


def _stem_word(st, w: str) -> str:
    """Stem a word, guarding against over-stemming.

    Snowball can collapse short words to a single char (Russian `иена`->`и`),
    which then collides with stopwords/other words. If the stem degenerates to
    <2 chars, keep the original word instead.
    """
    s = st.stemWord(w) if st else w
    return s if len(s) >= 2 else w


def stem_key(locale: str, keyword: str) -> str:
    """Canonical stem of a keyword (whole phrase) for equality comparison.

    Non-CJK: stem each word, join sorted — so "exchange rate" == "rate exchange"
    and singular/plural collapse. Spaceless (CJK/Thai): identity (lowercased), no stemming.
    """
    keyword = keyword.strip()
    if is_substring_indexed(locale):
        return keyword.lower()
    st = _stemmer(locale)
    ws = _words(keyword)
    if not ws:
        return keyword.lower()
    stems = [_stem_word(st, w) for w in ws]
    return " ".join(sorted(stems))


def _title_sub_index(locale: str, title: str, subtitle: str):
    """Return a membership test for 'is this keyword already in title/subtitle'."""
    if is_substring_indexed(locale):
        blob = f"{title or ''} {subtitle or ''}"
        return lambda kw: kw.strip() and kw.strip() in blob
    st = _stemmer(locale)
    ts_stems = set()
    for w in _words(f"{title or ''} {subtitle or ''}"):
        if len(w) < 2:
            continue  # 1-char tokens are stopwords/initials; Apple ignores them
        ts_stems.add(_stem_word(st, w))

    def covered(kw: str) -> bool:
        ws = _words(kw)
        if not ws:
            return False
        stems = [_stem_word(st, w) for w in ws]
        return all(s in ts_stems for s in stems)  # every word already indexed

    return covered


@dataclass
class KeywordAnalysis:
    locale: str
    keywords: list[str]
    length: int
    within_limit: bool
    overlaps_title_subtitle: list[str] = field(default_factory=list)
    internal_duplicates: list[str] = field(default_factory=list)
    multiword: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return (
            self.within_limit
            and not self.overlaps_title_subtitle
            and not self.internal_duplicates
        )

    def issues(self) -> list[str]:
        out = []
        if not self.within_limit:
            out.append(f"keyword field {self.length}/{KEYWORD_LIMIT} chars — over limit")
        if self.overlaps_title_subtitle:
            out.append("already in title/subtitle (wasted): " + ", ".join(self.overlaps_title_subtitle))
        if self.internal_duplicates:
            out.append("stem-duplicate keywords: " + ", ".join(self.internal_duplicates))
        if self.multiword:
            out.append("multi-word (split unless a word isn't indexed): " + ", ".join(self.multiword))
        return out


def split_field(keyword_field: str) -> list[str]:
    return [k.strip() for k in (keyword_field or "").split(",") if k.strip()]


def analyze_keywords(locale: str, title: str, subtitle: str, keyword_field: str) -> KeywordAnalysis:
    kws = split_field(keyword_field)
    covered = _title_sub_index(locale, title, subtitle)

    overlaps, dupes, multiword = [], [], []
    seen: dict[str, str] = {}
    for kw in kws:
        if covered(kw):
            overlaps.append(kw)
        key = stem_key(locale, kw)
        if key in seen:
            dupes.append(kw)
        else:
            seen[key] = kw
        if not is_substring_indexed(locale) and " " in kw:
            multiword.append(kw)

    length = len(keyword_field or "")
    return KeywordAnalysis(
        locale=locale,
        keywords=kws,
        length=length,
        within_limit=length <= KEYWORD_LIMIT,
        overlaps_title_subtitle=overlaps,
        internal_duplicates=dupes,
        multiword=multiword,
    )


def dedupe(locale: str, candidates: list[str], title: str, subtitle: str) -> list[str]:
    """Return candidates with title/subtitle overlaps and stem-duplicates removed,
    order preserved. The packing primitive used by budget/candidates.
    """
    covered = _title_sub_index(locale, title, subtitle)
    kept: list[str] = []
    seen: set[str] = set()
    for kw in candidates:
        kw = kw.strip()
        if not kw or covered(kw):
            continue
        if not is_substring_indexed(locale) and " " in kw:
            continue  # Apple auto-combines single keywords; drop multi-word phrases
        key = stem_key(locale, kw)
        if key in seen:
            continue
        seen.add(key)
        kept.append(kw)
    return kept
