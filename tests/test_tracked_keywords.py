from aso.clients.applyra_client import scope_tracked_rows

# Mimics the Applyra /keywords payload: every locale in one list, country filter
# ignored server-side. Numbers mirror the RU dashboard (бат 96/36, лира 12/39).
_ROWS = [
    {"keyword": "бат", "country": "RU", "lang": "ru-RU", "difficulty_score": 36, "traffic_score": 96, "current_rank": 23},
    {"keyword": "лира", "country": "RU", "lang": "ru-RU", "difficulty_score": 39, "traffic_score": 12, "current_rank": None},
    {"keyword": "иена", "country": "RU", "lang": "ru-RU", "difficulty_score": 44, "traffic_score": 12, "current_rank": 55},
    {"keyword": "yuan", "country": "DE", "lang": "de-DE", "difficulty_score": 23, "traffic_score": 96, "current_rank": None},
    {"keyword": "taux", "country": "CA", "lang": "fr-CA", "difficulty_score": 50, "traffic_score": 65, "current_rank": 4},
    {"keyword": "rate", "country": "CA", "lang": "en-CA", "difficulty_score": 54, "traffic_score": 50, "current_rank": 9},
]


def test_scopes_to_country_and_language():
    ru = scope_tracked_rows(_ROWS, "RU", "ru")
    assert [r["keyword"] for r in ru] == ["бат", "лира", "иена"]  # DE excluded


def test_disambiguates_shared_country_by_language():
    # en-CA and fr-CA share country CA; language family must split them.
    fr = scope_tracked_rows(_ROWS, "CA", "fr-CA")
    assert [r["keyword"] for r in fr] == ["taux"]
    en = scope_tracked_rows(_ROWS, "CA", "en-CA")
    assert [r["keyword"] for r in en] == ["rate"]


def test_kei_computed_and_sorted_best_first():
    ru = scope_tracked_rows(_ROWS, "RU", "ru")
    assert ru[0]["keyword"] == "бат"  # highest KEI sits first
    assert ru[0]["kei"] == 2.67  # 96 / 36
    # the weakest terms sink to the bottom (drop-first candidates), worst KEI last:
    # иена 12/44=0.27 < лира 12/39=0.31, so иена is last and лира second-to-last.
    assert [r["keyword"] for r in ru[-2:]] == ["лира", "иена"]
    assert ru[-1]["kei"] < ru[-2]["kei"] < 1
