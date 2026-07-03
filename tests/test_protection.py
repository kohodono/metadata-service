from aso.engine.indexing import analyze_keywords
from aso.engine.protection import KeywordEvidence, evaluate_protection
from aso.engine.validation import validate_proposal


def test_ranked_current_keyword_removed_requires_review():
    protection = evaluate_protection(
        locale="en-US",
        current_keyword_field="offline,travel,sgd",
        proposed_title="Waverate: Currency Converter",
        proposed_subtitle="Live Exchange Rate Calculator",
        proposed_keyword_field="offline,travel",
        evidence=[KeywordEvidence(term="sgd", source="appfigures", rank=12)],
    )

    assert protection.review_required
    assert [k.term for k in protection.removed_protected] == ["sgd"]
    assert any("protected current keywords removed: sgd" == issue for issue in protection.issues())


def test_evidence_scope_is_preserved_in_report():
    protection = evaluate_protection(
        locale="en-CA",
        current_keyword_field="cad",
        proposed_title="Waverate: Currency Converter",
        proposed_subtitle="Live Exchange Rate Calculator",
        proposed_keyword_field="money",
        evidence=[KeywordEvidence(term="cad", source="appfigures", scope="country_only", rank=6)],
    )

    assert protection.removed_protected[0].sources == ["appfigures"]
    assert protection.removed_protected[0].scopes == ["country_only"]
    assert protection.as_json()["removed_protected"][0]["scopes"] == ["country_only"]


def test_good_kei_without_rank_is_opportunity_not_protected_winner():
    protection = evaluate_protection(
        locale="en-US",
        current_keyword_field="offline,rub",
        proposed_title="Waverate: Currency Converter",
        proposed_subtitle="Live Exchange Rate Calculator",
        proposed_keyword_field="offline",
        evidence=[KeywordEvidence(term="rub", source="applyra_tracked", kei=1.4, traffic=42, difficulty=30)],
    )

    # Evidence-backed removal (measured KEI, no rank): a deliberate replacement
    # decision, not a review case — only protected winners and unknown terms block.
    assert not protection.review_required
    assert protection.issues() == []
    assert protection.removed_protected == []
    assert protection.removed_current[0].term == "rub"
    assert protection.removed_current[0].kei == 1.4
    assert protection.removed_current[0].reasons == ["unranked opportunity KEI 1.40"]


def test_current_keyword_without_evidence_removed_requires_review_but_is_not_protected():
    protection = evaluate_protection(
        locale="en-US",
        current_keyword_field="offline,sgd",
        proposed_title="Waverate: Currency Converter",
        proposed_subtitle="Live Exchange Rate Calculator",
        proposed_keyword_field="offline",
        evidence=[],
    )

    assert protection.review_required
    assert protection.removed_protected == []
    assert [k.term for k in protection.removed_current] == ["sgd"]
    assert "current keywords removed without rank/KEI evidence: sgd" in protection.issues()


def test_current_keyword_moved_to_subtitle_is_retained():
    protection = evaluate_protection(
        locale="en-US",
        current_keyword_field="offline,travel",
        proposed_title="Waverate: Currency Converter",
        proposed_subtitle="Live Exchange Rates Offline",
        proposed_keyword_field="travel",
        evidence=[KeywordEvidence(term="offline", source="appfigures", rank=8)],
    )

    assert [k.term for k in protection.protected_keywords] == ["offline"]
    assert protection.removed_current == []
    assert not protection.review_required


def test_validation_includes_protection_issues():
    title = "Waverate: Currency Converter"
    subtitle = "Live Exchange Rate Calculator"
    field = "offline"
    analysis = analyze_keywords("en-US", title, subtitle, field)
    protection = evaluate_protection(
        locale="en-US",
        current_keyword_field="offline,sgd",
        proposed_title=title,
        proposed_subtitle=subtitle,
        proposed_keyword_field=field,
        evidence=[KeywordEvidence(term="sgd", source="appfigures", rank=12)],
    )
    validation = validate_proposal(
        locale="en-US",
        declared_locale="en-US",
        title=title,
        subtitle=subtitle,
        keyword_candidates=["offline"],
        keyword_field=field,
        keyword_analysis=analysis,
        protection=protection,
    )

    assert not validation.ok
    assert "protected current keywords removed: sgd" in validation.issues
