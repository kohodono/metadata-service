from aso.agent.audit import AuditReport, build_audit_report


def test_clean_audit_is_ok():
    rpt = build_audit_report({"title_issues": [], "keyword_issues": []})
    assert rpt.ok
    assert rpt.hard_blockers == []
    assert rpt.review_required == []


def test_title_issue_maps_to_hard_blocker():
    rpt = build_audit_report({"title_issues": ["обмен валют — exchange service not provided"]})
    assert not rpt.ok
    assert any("title/subtitle overclaim" in b for b in rpt.hard_blockers)
    assert rpt.review_required == []


def test_keyword_issue_maps_to_review_required():
    rpt = build_audit_report({"keyword_issues": ["bitcoin — crypto off-limits"]})
    assert not rpt.ok
    assert rpt.hard_blockers == []
    assert any("keyword honesty" in r for r in rpt.review_required)


def test_rejected_subtitle_overclaim_is_hard_blocker_even_without_title_issues():
    # The real bug: the agent put the subtitle overclaim only in `rejected`, leaving
    # title_issues empty. Enforcement must still hard-block it by `field`.
    rpt = build_audit_report({
        "title_issues": [],
        "keyword_issues": [],
        "rejected": [{"term": "обмен", "field": "subtitle", "reason": "exchange service not provided"}],
    })
    assert not rpt.ok
    assert any("title/subtitle overclaim" in b and "обмен" in b for b in rpt.hard_blockers)
    assert rpt.review_required == []


def test_rejected_keyword_field_maps_to_review_not_hard():
    rpt = build_audit_report({"rejected": [{"term": "bitcoin", "field": "keywords", "reason": "crypto"}]})
    assert not rpt.ok
    assert rpt.hard_blockers == []
    assert any("keyword honesty" in r and "bitcoin" in r for r in rpt.review_required)


def test_rejected_entries_parsed_with_field_and_reason():
    rpt = build_audit_report({
        "rejected": [
            {"term": "обмен валют", "field": "title", "reason": "exchange service"},
            {"term": "", "reason": "dropped — no term"},  # ignored (no term)
        ],
        "notes": ["looks mostly honest"],
    })
    assert rpt.rejected == [{"term": "обмен валют", "field": "title", "reason": "exchange service"}]
    assert rpt.notes == ["looks mostly honest"]


def test_as_json_round_trips_shape():
    rpt = AuditReport(title_issues=["x"], keyword_issues=["y"])
    assert build_audit_report(rpt.as_json()).hard_blockers == rpt.hard_blockers
