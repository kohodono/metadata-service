from datetime import date
import json

import anyio
import pytest

from aso.config import load_app
from aso.engine.measurement import build_measurement_plan, compare_measurement_terms, snapshot_terms
from aso.engine.protection import KeywordEvidence
from aso.measure import measure_run


def test_measurement_plan_marks_retained_removed_and_added_terms():
    plan = build_measurement_plan(
        locale="en-US",
        current_keyword_field="offline,travel,sgd",
        proposed_keyword_field="offline,history,chart",
        evidence=[
            KeywordEvidence(term="offline", source="appfigures", scope="country_only", rank=8),
            KeywordEvidence(term="sgd", source="applyra_tracked", scope="locale_exact", kei=1.2, traffic=20, difficulty=16),
            KeywordEvidence(term="history", source="appfigures", scope="country_only", rank=40),
        ],
        captured_on=date(2026, 6, 26),
    )

    assert plan.captured_on == "2026-06-26"
    assert plan.earliest_check_on == "2026-07-03"
    assert plan.recommended_check_on == "2026-07-10"
    roles = {term.term: term.role for term in plan.terms}
    assert roles == {
        "offline": "retained",
        "travel": "removed",
        "sgd": "removed",
        "history": "added",
        "chart": "added",
    }
    sgd = next(term for term in plan.terms if term.term == "sgd")
    assert sgd.kei == 1.2


def test_snapshot_terms_uses_latest_evidence_for_baseline_terms():
    baseline_terms = [
        {"term": "history", "role": "added", "retained": True},
        {"term": "offline", "role": "retained", "retained": True},
    ]
    after = snapshot_terms(
        "en-US",
        baseline_terms,
        [KeywordEvidence(term="history", source="appfigures", scope="country_only", rank=18)],
    )

    assert after[0]["term"] == "history"
    assert after[0]["rank"] == 18
    assert after[1]["term"] == "offline"
    assert after[1]["rank"] is None


def test_compare_measurement_terms_reports_rank_delta():
    comparison = compare_measurement_terms(
        before=[{"term": "history", "role": "added", "rank": 40, "kei": None}],
        after=[{"term": "history", "rank": 18, "kei": 1.1}],
    )

    assert comparison == [
        {
            "term": "history",
            "role": "added",
            "before_rank": 40,
            "after_rank": 18,
            "rank_delta": 22,
            "before_kei": None,
            "after_kei": 1.1,
        }
    ]


def test_measure_run_rejects_proposal_that_was_not_verified_applied(tmp_path):
    (tmp_path / "ru.json").write_text(json.dumps({
        "locale": "ru",
        "lifecycle": {
            "stage": "proposed",
            "applied_to_app_store": False,
            "measurement_eligible": False,
        },
    }))

    with pytest.raises(ValueError, match="no ASC-verified applied locales"):
        anyio.run(lambda: measure_run(load_app("waverate"), tmp_path))
