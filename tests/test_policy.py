from aso.engine.policy import ensure_ranked_current_candidates
from aso.engine.protection import KeywordEvidence


def test_ranked_current_asc_terms_are_prioritized_but_tracked_unranked_are_not():
    result = ensure_ranked_current_candidates(
        locale="en-US",
        current_keyword_field="offline,travel,usd",
        proposed_title="Currency Converter",
        proposed_subtitle="Live Rates",
        candidates=["calculator", "offline"],
        evidence=[
            KeywordEvidence(term="travel", source="sonar_ranked", rank=8),
            KeywordEvidence(term="usd", source="sonar_tracked", kei=2.0),
        ],
    )

    assert result == ["travel", "calculator", "offline"]
