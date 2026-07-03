import json

from aso.config import AppConfig, Secrets
from aso.locales import (
    local_android_languages,
    local_ios_languages,
    local_languages,
    market_mapping_gaps,
    normalize_android_tag,
    resolve_proposal_locales,
    same_language_siblings,
)


def test_same_language_siblings_groups_by_language():
    pool = ["en-US", "en-CA", "es-ES", "es-MX", "th", "zh-Hans", "zh-Hant"]
    assert same_language_siblings("en-CA", pool) == ["en-US"]
    assert sorted(same_language_siblings("es-ES", pool)) == ["es-MX"]
    # zh-Hant's anchor is its zh-Hans sibling (shared `zh` cluster)
    assert same_language_siblings("zh-Hant", pool) == ["zh-Hans"]
    # a standalone language has no siblings
    assert same_language_siblings("th", pool) == []


def _app(root, locales=None) -> AppConfig:
    return AppConfig(
        name="testapp",
        asc_app_id="1",
        appfigures_product_id="2",
        applyra_app_id="3",
        bundle_id="com.example.test",
        source_path=root,
        ios_glob="**/*.swift",
        android_glob="apps/android/**/res/values*/strings.xml",
        locales=locales or ["fallback"],
        secrets=Secrets(asc_issuer_id="", asc_key_id="", asc_key_pem=""),
    )


def test_local_ios_languages_from_xcstrings(tmp_path):
    catalog = tmp_path / "apps/ios/App/Lang/Localizable.xcstrings"
    catalog.parent.mkdir(parents=True)
    catalog.write_text(
        json.dumps(
            {
                "sourceLanguage": "en",
                "strings": {
                    "hello": {
                        "localizations": {
                            "es": {"stringUnit": {"state": "translated", "value": "hola"}},
                            "it": {"stringUnit": {"state": "translated", "value": "ciao"}},
                            "zh-Hant": {"stringUnit": {"state": "translated", "value": "你好"}},
                            "pt-BR": {"stringUnit": {"state": "translated", "value": "ola"}},
                        }
                    }
                },
            }
        )
    )

    assert local_ios_languages(_app(tmp_path)) == {"en", "es", "it", "pt-BR", "zh-Hant"}


def test_local_android_languages_from_values_dirs(tmp_path):
    for dirname in ("values", "values-in", "values-pt-rBR", "values-zh-rCN"):
        strings = tmp_path / f"apps/android/app/src/main/res/{dirname}/strings.xml"
        strings.parent.mkdir(parents=True)
        strings.write_text("<resources />")

    assert local_android_languages(_app(tmp_path)) == {"en", "id", "pt-BR", "zh-Hans"}
    assert normalize_android_tag("in") == "id"
    assert normalize_android_tag("pt-rBR") == "pt-BR"
    assert normalize_android_tag("zh-rCN") == "zh-Hans"
    assert normalize_android_tag("zh-rTW") == "zh-Hant"


def test_resolve_proposal_locales_merges_asc_with_local_initial_targets(tmp_path):
    catalog = tmp_path / "apps/ios/App/Lang/Localizable.xcstrings"
    catalog.parent.mkdir(parents=True)
    catalog.write_text(
        json.dumps(
            {
                "sourceLanguage": "en",
                "strings": {
                    "hello": {
                        "localizations": {
                            "es": {"stringUnit": {"state": "translated", "value": "hola"}},
                            "it": {"stringUnit": {"state": "translated", "value": "ciao"}},
                        }
                    }
                },
            }
        )
    )

    asc_metadata = {
        "en-CA": {"name": "existing English Canada"},
        "es-MX": {"name": "existing Spanish Mexico"},
        "fr-CA": {"name": "remote locale without local support"},
    }

    resolved = resolve_proposal_locales(_app(tmp_path), asc_metadata)

    assert resolved[:2] == ["en-CA", "es-MX"]
    assert "fr-CA" not in resolved
    assert "en-US" in resolved  # local source language initial target
    assert "es-ES" in resolved  # local Spanish initial target
    assert "it" in resolved  # new local translation with no ASC metadata yet
    assert "en-GB" not in resolved  # do not invent extra English storefronts


def test_resolve_proposal_locales_falls_back_to_asc_if_local_scan_is_empty(tmp_path):
    resolved = resolve_proposal_locales(
        _app(tmp_path, locales=["configured"]),
        {"en-US": {"name": "remote"}, "fr-FR": {"name": "remote"}},
    )
    assert resolved == ["en-US", "fr-FR"]


def test_local_languages_merges_ios_and_android(tmp_path):
    catalog = tmp_path / "Localizable.xcstrings"
    catalog.write_text(json.dumps({"sourceLanguage": "en", "strings": {}}))
    strings = tmp_path / "apps/android/app/src/main/res/values-tr/strings.xml"
    strings.parent.mkdir(parents=True)
    strings.write_text("<resources />")

    assert local_languages(_app(tmp_path)) == {"en", "tr"}


def test_market_mapping_gaps_reports_unknown_asc_and_local_languages(tmp_path):
    catalog = tmp_path / "Localizable.xcstrings"
    catalog.write_text(
        json.dumps(
            {
                "sourceLanguage": "en",
                "strings": {
                    "hello": {
                        "localizations": {
                            "nl": {"stringUnit": {"state": "translated", "value": "hoi"}}
                        }
                    }
                },
            }
        )
    )

    gaps = market_mapping_gaps(
        _app(tmp_path),
        {"en-US": {"name": "mapped"}, "nl-NL": {"name": "unmapped"}},
    )

    assert gaps["asc_without_market_mapping"] == ["nl-NL"]
    assert gaps["local_languages_without_store_target"] == ["nl"]
