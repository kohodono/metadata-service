from aso.engine import budget, locale_clusters as lc


def test_pack_respects_limit_and_priority():
    cands = ["calculator", "money", "chart", "history", "foreign", "travel"]
    r = budget.pack_keywords("en-US", cands, "Waverate: Currency Converter", "Live & Offline")
    assert r.within_limit
    assert r.length <= 100
    # priority order preserved among the ones that fit
    assert r.used == [c for c in cands if c in r.used]
    assert r.used[0] == "calculator"


def test_pack_dedupes_against_title_subtitle():
    cands = ["offline", "calculator", "money"]
    r = budget.pack_keywords("en-US", cands, "Currency Converter", "Live & Offline")
    assert "offline" not in r.used  # overlaps subtitle


def test_pack_drops_overflow_but_fits_shorter_later():
    # First candidate is huge and overflows a tiny limit; a short later one fits.
    r = budget.pack_keywords("en-US", ["x" * 90, "ab", "cd"], "T", "S", limit=10)
    assert "ab" in r.used and "cd" in r.used
    assert ("x" * 90) in r.dropped


def test_language_clusters():
    locs = ["en-US", "en-CA", "es-ES", "es-MX", "de-DE", "ru"]
    clusters = lc.language_clusters(locs)
    assert clusters["en"] == ["en-US", "en-CA"]
    assert clusters["es"] == ["es-ES", "es-MX"]
    assert "de" not in clusters  # single variant
    assert "ru" not in clusters


def test_leak_detection_flags_en_ca_niche():
    meta = {
        "en-US": {"name": "Waverate: Currency Converter", "subtitle": "Calculator, Exchange & Offline"},
        "en-CA": {"name": "Waverate: CAD & USD Converter", "subtitle": "CAD/USD Rates, Live & Offline"},
    }
    warns = lc.leak_warnings(["en-US", "en-CA"], meta)
    # en-CA carries cad/usd that en-US doesn't -> should be flagged as a leak
    assert any("en-CA" in w and "cad" in w.lower() for w in warns)
