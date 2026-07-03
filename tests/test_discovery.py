from aso.engine.discovery import build_seed_terms, discover_candidates
from aso.engine.features import FeatureInventory


class FakeApplyra:
    def __init__(self):
        self.inspect_calls = []
        self.autocomplete_calls = []
        self.niche_calls = []

    def inspect(self, keyword, country, lang, store="ITUNES"):
        self.inspect_calls.append((keyword, country, lang, store))
        data = {
            "currency converter": {
                "difficulty": 50,
                "traffic": 80,
                "kei": 1.6,
                "kei_level": "good",
                "related": ["exchange rate", "money calculator"],
            },
            "offline": {
                "difficulty": 20,
                "traffic": 10,
                "kei": 0.5,
                "related": ["offline converter"],
            },
        }
        return data.get(keyword, {"difficulty": 70, "traffic": 20, "kei": 0.29, "related": []})

    def autocomplete(self, prefix, country, lang, store="ITUNES", limit=15):
        self.autocomplete_calls.append((prefix, country, lang, store, limit))
        suggestions = {
            "currency converter": ["currency converter app", "currency exchange"],
            "currency": ["currency rate"],
            "converter": ["converter calculator"],
            "offline": ["offline currency"],
        }
        return suggestions.get(prefix, [])

    def niche_analysis(self, topic, country, lang, store="ITUNES", limit=20):
        self.niche_calls.append((topic, country, lang, store, limit))
        if topic == "currency converter":
            return [
                {"keyword": "travel exchange rates", "difficulty": 31, "traffic": 68, "kei": 2.19},
                {"keyword": "forex trading", "difficulty": 80, "traffic": 95, "kei": 1.19},
            ]
        return []


def test_build_seed_terms_uses_requested_current_and_inventory_hints():
    seeds = build_seed_terms(
        locale="en-US",
        current={
            "name": "Waverate: Currency Converter",
            "subtitle": "Live Exchange Calculator",
            "keywords": "offline,travel,currency",
        },
        # seed_hints come from the inventory agent now (not a regex ship->seed map)
        features=FeatureInventory(ships=["offline mode", "calculator"], seed_hints=["calculator"]),
        requested=["currency converter", "Currency Converter"],
    )

    assert seeds[0] == "currency converter"
    assert seeds[1] == "offline"
    assert "travel" in seeds and "currency" in seeds
    assert "Waverate" in seeds  # current ASC title gets its own quota
    assert "calculator" in seeds


def test_discover_candidates_expands_related_and_autocomplete_with_scores():
    report = discover_candidates(
        applyra=FakeApplyra(),
        country="US",
        lang="en-US",
        locale="en-US",
        current={"keywords": "offline"},
        features=FeatureInventory(ships=[]),
        seeds=["currency converter"],
        max_seeds=2,
        max_niche_seeds=0,
        max_candidates=10,
    )

    terms = [c.term for c in report.candidates]
    assert terms[0] == "currency converter"
    assert "exchange rate" in terms
    assert "currency converter app" in terms
    assert report.candidates[0].kei == 1.6
    assert set(report.candidates[0].sources) == {"inspect", "seed"}
    assert report.source_errors == []


def test_discover_candidates_records_source_errors_without_failing():
    class BrokenAutocomplete(FakeApplyra):
        def autocomplete(self, prefix, country, lang, store="ITUNES", limit=15):
            raise RuntimeError("quota")

    report = discover_candidates(
        applyra=BrokenAutocomplete(),
        country="US",
        lang="en-US",
        locale="en-US",
        current={},
        features=FeatureInventory(),
        seeds=["currency converter"],
    )

    assert report.candidates
    assert any("autocomplete failed" in e for e in report.source_errors)


def test_discover_candidates_scores_expansion_terms_so_new_winners_rise():
    """A related/autocomplete term that is a strong opportunity must be
    inspect-scored and outrank the seed — not sink as an unscored string."""

    class EnrichApplyra(FakeApplyra):
        def inspect(self, keyword, country, lang, store="ITUNES"):
            self.inspect_calls.append((keyword, country, lang, store))
            if keyword == "currency converter":
                return {"difficulty": 50, "traffic": 60, "kei": 1.2, "related": ["money exchange"]}
            if keyword == "money exchange":  # a NEW term that's actually the best opportunity
                return {"difficulty": 10, "traffic": 90, "kei": 9.0, "related": []}
            return {"difficulty": 70, "traffic": 20, "kei": 0.29, "related": []}

    fake = EnrichApplyra()
    report = discover_candidates(
        applyra=fake,
        country="US",
        lang="en-US",
        locale="en-US",
        current={},
        features=FeatureInventory(),
        seeds=["currency converter"],
        max_seeds=1,
        max_niche_seeds=0,
        max_candidates=10,
    )

    by_term = {c.term: c for c in report.candidates}
    enriched = by_term["money exchange"]
    assert enriched.kei == 9.0 and enriched.difficulty == 10  # was a bare related string, now scored
    assert "inspect_enrich" in enriched.sources
    assert report.candidates[0].term == "money exchange"  # outranks the seed on its own data


def test_discover_candidates_enrich_disabled_leaves_expansion_unscored():
    report = discover_candidates(
        applyra=FakeApplyra(),
        country="US",
        lang="en-US",
        locale="en-US",
        current={},
        features=FeatureInventory(),
        seeds=["currency converter"],
        max_seeds=1,
        max_niche_seeds=0,
        max_enrich=0,
        max_candidates=10,
    )

    related = next(c for c in report.candidates if c.term == "exchange rate")
    assert related.kei is None and related.difficulty is None


def test_discover_candidates_limits_niche_analysis_to_first_seed():
    fake = FakeApplyra()

    report = discover_candidates(
        applyra=fake,
        country="US",
        lang="en-US",
        locale="en-US",
        current={},
        features=FeatureInventory(),
        seeds=["currency converter", "offline"],
        max_niche_seeds=1,
    )

    assert fake.niche_calls == [("currency converter", "US", "en-US", "ITUNES", 12)]
    candidate = next(c for c in report.candidates if c.term == "travel exchange rates")
    assert "niche_analysis" in candidate.sources
    assert candidate.kei == 2.19
