from aso.clients.sonar_client import SonarClient, SonarResearch, _latest_rank


class FakeSearchSonar(SonarClient):
    """SonarClient with /keywords/search stubbed."""

    def __init__(self, rows):
        super().__init__("aso_test")
        self._rows = rows
        self.calls = 0

    def _get(self, path, params=None, timeout=30):
        self.calls += 1
        return {"data": self._rows}


def test_keyword_search_normalizes_and_computes_kei():
    c = FakeSearchSonar([
        {"keyword": "курс валют", "difficulty": 50, "popularity": 40, "results_count": 10},
        {"keyword": "курс", "difficulty": 0, "popularity": 5},  # diff 0 -> kei None
    ])
    out = c.keyword_search("курс валют", "RU")
    assert out[0] == {"keyword": "курс валют", "difficulty": 50, "traffic": 40, "kei": 0.8, "results_count": 10}
    assert out[1]["kei"] is None


def test_sonar_research_inspect_autocomplete_and_cache():
    c = FakeSearchSonar([
        {"keyword": "курс валют", "difficulty": 50, "popularity": 40},
        {"keyword": "курс доллара", "difficulty": 30, "popularity": 60},
    ])
    r = SonarResearch(c)
    d = r.inspect("курс валют", "RU", "ru-RU")
    assert d["difficulty"] == 50 and d["traffic"] == 40 and d["kei"] == 0.8
    assert d["related"] == ["курс доллара"]  # the other suggestion
    before = c.calls
    assert r.autocomplete("курс валют", "RU", "ru-RU") == ["курс валют", "курс доллара"]
    assert c.calls == before  # same query served from cache, no extra API call


class FakeSonar(SonarClient):
    """SonarClient with the two network calls stubbed by fixtures."""

    def __init__(self, keywords, rankings):
        super().__init__("aso_test")
        self._kw = keywords
        self._rk = rankings

    def app_keywords(self, app_id):
        return self._kw

    def app_rankings(self, app_id):
        return self._rk


def test_latest_rank_picks_newest_by_date_and_delta():
    # entries out of order; newest measured_at wins, delta>0 = improved
    rank, delta = _latest_rank(
        [{"rank": 5, "measured_at": "2026-06-28"}, {"rank": 3, "measured_at": "2026-06-29"}]
    )
    assert rank == 3 and delta == 2


def test_latest_rank_empty_or_missing():
    assert _latest_rank([]) == (None, None)
    assert _latest_rank(None) == (None, None)
    assert _latest_rank([{"measured_at": "2026-06-29"}]) == (None, None)  # no rank field


def test_ranked_terms_joins_scopes_to_country_and_computes_kei():
    kws = [
        {"keyword_id": "a", "keyword": "бат", "country": "ru", "popularity": 24, "difficulty": 12},
        {"keyword_id": "b", "keyword": "euro", "country": "de", "popularity": 20, "difficulty": 40},
        {"keyword_id": "c", "keyword": "foo", "country": "ru", "popularity": 5, "difficulty": 10},
    ]
    rks = [
        {"keyword_id": "a", "keyword": "бат", "history": [
            {"rank": 30, "measured_at": "2026-06-28"}, {"rank": 23, "measured_at": "2026-06-29"}]},
        {"keyword_id": "b", "keyword": "euro", "history": [{"rank": 5, "measured_at": "2026-06-29"}]},
        # "foo" has no ranking row -> dropped
    ]
    client = FakeSonar(kws, rks)

    ru = client.ranked_terms("app", country="RU")
    assert [t.term for t in ru] == ["бат"]  # scoped to RU; unranked "foo" dropped
    assert ru[0].rank == 23 and ru[0].delta == 7  # 30 -> 23 improved by 7
    assert ru[0].kei == 2.0  # 24 / 12

    de = client.ranked_terms("app", country="de")  # case-insensitive country match
    assert [t.term for t in de] == ["euro"]
    assert de[0].kei == 0.5  # 20 / 40


def test_ranked_terms_include_unranked_returns_tracked_without_rank():
    kws = [
        {"keyword_id": "a", "keyword": "бат", "country": "ru", "popularity": 24, "difficulty": 12},
        {"keyword_id": "b", "keyword": "обмен", "country": "ru", "popularity": 40, "difficulty": 20},  # tracked, no rank
    ]
    rks = [{"keyword_id": "a", "keyword": "бат", "history": [{"rank": 21, "measured_at": "2026-06-29"}]}]
    c = FakeSonar(kws, rks)
    assert [t.term for t in c.ranked_terms("app", "RU")] == ["бат"]  # default: ranked only
    full = {t.term: t for t in c.ranked_terms("app", "RU", include_unranked=True)}
    assert set(full) == {"бат", "обмен"}
    assert full["обмен"].rank is None and full["обмен"].kei == 2.0  # 40/20, carries KEI for protection


def test_ranked_terms_no_country_returns_all_ranked_sorted_by_rank():
    kws = [
        {"keyword_id": "a", "keyword": "x", "country": "ru", "popularity": 10, "difficulty": 5},
        {"keyword_id": "b", "keyword": "y", "country": "de", "popularity": 10, "difficulty": 5},
    ]
    rks = [
        {"keyword_id": "a", "keyword": "x", "history": [{"rank": 40, "measured_at": "2026-06-29"}]},
        {"keyword_id": "b", "keyword": "y", "history": [{"rank": 12, "measured_at": "2026-06-29"}]},
    ]
    terms = FakeSonar(kws, rks).ranked_terms("app")
    assert [t.term for t in terms] == ["y", "x"]  # best (lowest) rank first
