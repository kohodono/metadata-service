"""Locale discovery from App Store Connect metadata and local app translations."""

from __future__ import annotations

import json
import re
from pathlib import Path

from aso.config import AppConfig
from aso.engine.indexing import lang_of
from aso.engine.locale_clusters import language_clusters
from aso.markets import LOCALE_MARKETS


_ANDROID_VALUES_RE = re.compile(r"values(?:-(?P<tag>[^/]+))?$")


def same_language_siblings(locale: str, all_locales: list[str]) -> list[str]:
    """Locales in `all_locales` sharing `locale`'s language cluster, minus itself.

    Reuses `language_clusters` so cross-locale logic has one definition. Note
    zh-Hans/zh-Hant share the `zh` cluster — intended here, since zh-Hant
    transcreates from its zh-Hans sibling.
    """
    cluster = language_clusters(all_locales).get(lang_of(locale), [])
    return [loc for loc in cluster if loc != locale]


def local_ios_languages(app: AppConfig) -> set[str]:
    """Discover language tags present in local iOS string catalogs."""
    langs: set[str] = set()
    for path in _source_root(app).glob("**/*.xcstrings"):
        try:
            data = json.loads(path.read_text())
        except (OSError, json.JSONDecodeError):
            continue
        source = data.get("sourceLanguage")
        if source:
            langs.add(str(source))
        for entry in (data.get("strings") or {}).values():
            if isinstance(entry, dict):
                langs.update(str(k) for k in (entry.get("localizations") or {}))
    return {normalize_language_tag(tag) for tag in langs if tag}


def local_android_languages(app: AppConfig) -> set[str]:
    """Discover language tags present in Android values*/strings.xml folders."""
    langs: set[str] = set()
    if not app.android_glob:
        return langs
    root = _source_root(app)
    for path in root.glob(app.android_glob):
        if not path.is_file():
            continue
        m = _ANDROID_VALUES_RE.match(path.parent.name)
        if not m:
            continue
        tag = m.group("tag")
        langs.add(normalize_android_tag(tag) if tag else "en")
    return langs


def local_languages(app: AppConfig) -> set[str]:
    """Discover local language tags, preferring iOS but merging Android too."""
    return local_ios_languages(app) | local_android_languages(app)


def resolve_proposal_locales(app: AppConfig, asc_metadata: dict[str, dict]) -> list[str]:
    """Return locales to propose by default.

    ASC is the source of current App Store metadata. Local translations add
    initial-generation targets for languages that already ship in the app but do
    not yet have App Store metadata. `apps.toml` locales remain a fallback for
    old configs or local discovery failures.
    """
    local = local_languages(app)
    asc_locales = [loc for loc in asc_metadata if _is_supported_store_locale(loc, local)]
    local_initial = _store_locales_from_local_languages(local)

    resolved = _ordered_unique([*asc_locales, *local_initial])
    if resolved:
        return resolved
    return list(app.locales)


def normalize_language_tag(tag: str) -> str:
    tag = tag.strip().replace("_", "-")
    if not tag:
        return tag
    parts = tag.split("-")
    if len(parts) == 1:
        return parts[0].lower()
    language = parts[0].lower()
    rest = [p.upper() if len(p) == 2 else p.title() if len(p) == 4 else p for p in parts[1:]]
    normalized = "-".join([language, *rest])
    if normalized in {"zh-CN", "zh-SG"}:
        return "zh-Hans"
    if normalized in {"zh-TW", "zh-HK", "zh-MO"}:
        return "zh-Hant"
    return normalized


def normalize_android_tag(tag: str | None) -> str:
    if not tag:
        return "en"
    tag = tag.replace("-r", "-")
    # Android historically used "in" for Indonesian.
    if tag == "in":
        tag = "id"
    return normalize_language_tag(tag)


def _source_root(app: AppConfig) -> Path:
    return app.source_path


def _is_supported_store_locale(locale: str, local_languages: set[str]) -> bool:
    if not local_languages:
        return True
    return any(_language_supports_locale(tag, locale) for tag in local_languages)


def _store_locales_from_local_languages(local_languages: set[str]) -> list[str]:
    out: list[str] = []
    for locale in LOCALE_MARKETS:
        if any(_language_supports_locale(tag, locale) and _is_primary_local_target(tag, locale) for tag in local_languages):
            out.append(locale)
    return out


def _language_supports_locale(language_tag: str, locale: str) -> bool:
    language_tag = normalize_language_tag(language_tag)
    locale = normalize_language_tag(locale)
    if language_tag == locale:
        return True
    if language_tag in {"zh-Hans", "zh-Hant"} or locale in {"zh-Hans", "zh-Hant"}:
        return False
    return "-" not in language_tag and locale.split("-")[0] == language_tag


def _is_primary_local_target(language_tag: str, locale: str) -> bool:
    """Avoid inventing extra storefront variants from one base translation."""
    language_tag = normalize_language_tag(language_tag)
    locale = normalize_language_tag(locale)
    if language_tag == locale:
        return True

    primary_by_language = {
        "en": "en-US",
        "es": "es-ES",
        "fr": "fr-FR",
        "de": "de-DE",
    }
    return primary_by_language.get(language_tag, locale) == locale


def _ordered_unique(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        if item and item not in seen:
            seen.add(item)
            out.append(item)
    return out


def market_mapping_gaps(app: AppConfig, asc_metadata: dict[str, dict]) -> dict[str, list[str]]:
    """Find discovered ASC/local locales that cannot be mapped to known markets."""
    local = local_languages(app)
    asc_locales = sorted(asc_metadata)
    mapped_local_languages = {
        tag
        for tag in local
        if any(_language_supports_locale(tag, locale) for locale in LOCALE_MARKETS)
    }
    return {
        "asc_without_market_mapping": [loc for loc in asc_locales if loc not in LOCALE_MARKETS],
        "local_languages_without_store_target": sorted(local - mapped_local_languages),
    }
