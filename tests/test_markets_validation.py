from aso.agent.audit import AuditReport
from aso.engine.indexing import analyze_keywords
from aso.engine.validation import validate_proposal
from aso.markets import market_for


def test_applyra_lang_mapping_for_non_region_app_store_locales():
    assert market_for("ja").country == "JP"
    assert market_for("ja").lang == "ja-JP"
    assert market_for("ko").country == "KR"
    assert market_for("ko").lang == "ko-KR"
    assert market_for("zh-Hans").country == "CN"
    assert market_for("zh-Hans").lang == "zh-CN"
    assert market_for("zh-Hant").country == "TW"
    assert market_for("zh-Hant").lang == "zh-TW"


def test_unknown_locale_market_fails_fast():
    try:
        market_for("xx-YY")
    except ValueError as e:
        assert "unsupported locale market mapping" in str(e)
    else:
        raise AssertionError("unknown locale should not silently fall back to US")


def test_validation_rejects_title_and_subtitle_over_limit():
    title = "Waverate Currency Converter Tool"
    subtitle = "Live Exchange Rate Calculator"
    field = "offline,money,travel"
    analysis = analyze_keywords("en-US", title, subtitle, field)
    validation = validate_proposal(
        locale="en-US",
        declared_locale="en-US",
        title=title,
        subtitle=subtitle,
        keyword_candidates=["offline", "money", "travel"],
        keyword_field=field,
        keyword_analysis=analysis,
    )
    assert not validation.ok
    assert validation.hard_blockers
    assert any("title 32/30" in issue for issue in validation.issues)


def test_audit_title_overclaim_is_hard_blocker_keyword_is_review():
    """Honesty now comes from the auditor agent: title/subtitle overclaim → hard
    blocker; keyword-honesty issue → review-required (the обмен-валют-in-title case)."""
    title = "Waverate: Обмен валют"
    subtitle = "Конвертер, калькулятор"
    field = "курс,доллар,bitcoin"
    analysis = analyze_keywords("ru", title, subtitle, field)
    audit = AuditReport(
        title_issues=["обмен валют — exchange service the app does not provide"],
        keyword_issues=["bitcoin — crypto is off-limits"],
    )
    validation = validate_proposal(
        locale="ru",
        declared_locale="ru",
        title=title,
        subtitle=subtitle,
        keyword_candidates=["курс", "доллар", "bitcoin"],
        keyword_field=field,
        keyword_analysis=analysis,
        audit=audit,
    )
    assert not validation.ok
    assert any("title/subtitle overclaim" in i for i in validation.hard_blockers)
    assert any("keyword honesty" in i for i in validation.review_required)


def test_clean_audit_does_not_block():
    analysis = analyze_keywords("en-US", "Waverate: Converter", "Live rates & calculator", "offline,travel")
    validation = validate_proposal(
        locale="en-US",
        declared_locale="en-US",
        title="Waverate: Converter",
        subtitle="Live rates & calculator",
        keyword_candidates=["offline", "travel"],
        keyword_field="offline,travel",
        keyword_analysis=analysis,
        audit=AuditReport(),  # clean
    )
    assert validation.ok


def test_validation_requires_declared_locale_to_match_expected_locale():
    title = "Waverate: Currency Converter"
    subtitle = "Live Exchange Calculator"
    field = "offline,money,travel"
    analysis = analyze_keywords("en-US", title, subtitle, field)
    validation = validate_proposal(
        locale="en-US",
        declared_locale="fr-FR",
        title=title,
        subtitle=subtitle,
        keyword_candidates=["offline", "money", "travel"],
        keyword_field=field,
        keyword_analysis=analysis,
    )

    assert not validation.ok
    assert "agent JSON locale mismatch: expected en-US, got fr-FR" in validation.hard_blockers


def test_validation_requires_mandatory_fields():
    analysis = analyze_keywords("en-US", "", "", "")
    validation = validate_proposal(
        locale="en-US",
        declared_locale=None,
        title="",
        subtitle="",
        keyword_candidates=[],
        keyword_field="",
        keyword_analysis=analysis,
    )

    assert not validation.ok
    assert "agent JSON missing locale" in validation.hard_blockers
    assert "title is required" in validation.hard_blockers
    assert "subtitle is required" in validation.hard_blockers
    assert "keyword candidates are required" in validation.hard_blockers


def test_initial_metadata_requires_non_empty_packed_keyword_field():
    title = "Waverate"
    subtitle = "Currency Converter"
    analysis = analyze_keywords("en-US", title, subtitle, "")
    validation = validate_proposal(
        locale="en-US",
        declared_locale="en-US",
        title=title,
        subtitle=subtitle,
        keyword_candidates=["currency"],
        keyword_field="",
        keyword_analysis=analysis,
        is_initial_metadata=True,
    )

    assert not validation.ok
    assert "initial metadata requires a non-empty packed keyword field" in validation.hard_blockers


def test_existing_metadata_empty_keyword_field_is_warning_only():
    title = "Waverate"
    subtitle = "Currency Converter"
    analysis = analyze_keywords("en-US", title, subtitle, "")
    validation = validate_proposal(
        locale="en-US",
        declared_locale="en-US",
        title=title,
        subtitle=subtitle,
        keyword_candidates=["currency"],
        keyword_field="",
        keyword_analysis=analysis,
        is_initial_metadata=False,
    )

    assert validation.ok
    assert validation.warnings == ["packed keyword field is empty"]
