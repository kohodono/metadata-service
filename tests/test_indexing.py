from aso.engine import indexing as ix


def test_offline_overlap_with_subtitle_en():
    a = ix.analyze_keywords(
        "en-US",
        "Waverate: Currency Converter",
        "Exchange Rates: Live & Offline",
        "calc,money,offline,travel,foreign,exchange",
    )
    # 'offline' is in the subtitle; 'exchange' is in the subtitle too.
    assert "offline" in a.overlaps_title_subtitle
    assert "exchange" in a.overlaps_title_subtitle
    assert "money" not in a.overlaps_title_subtitle


def test_singular_plural_stem_dupe_es():
    a = ix.analyze_keywords("es-ES", "Waverate", "", "divisa,divisas,moneda")
    assert "divisas" in a.internal_duplicates
    assert "moneda" not in a.internal_duplicates


def test_multiword_flagged_en():
    a = ix.analyze_keywords("en-US", "Waverate", "", "exchange rate,money")
    assert "exchange rate" in a.multiword


def test_dedupe_drops_overlap_and_dupe():
    kept = ix.dedupe(
        "en-US",
        ["offline", "money", "moneys", "chart"],
        "Currency Converter",
        "Live & Offline",
    )
    assert kept == ["money", "chart"]  # offline overlaps subtitle; 'moneys' stems to money


def test_dedupe_drops_multiword_for_spaced_scripts():
    # Apple auto-combines single keywords, so multi-word phrases are dropped (ru/en).
    assert ix.dedupe("ru", ["курс", "курс доллара", "доллар", "история курса"], "", "") == ["курс", "доллар"]
    assert ix.dedupe("en-US", ["rate", "exchange rate", "chart"], "", "") == ["rate", "chart"]
    # spaceless scripts (ja) are not word-split, so a spaced term is kept as-is
    assert "円 ドル" in ix.dedupe("ja", ["円 ドル", "ドル"], "", "")


def test_over_limit_detected():
    field = ",".join(["keyword"] * 20)  # well over 100 chars
    a = ix.analyze_keywords("en-US", "T", "S", field)
    assert not a.within_limit
    assert not a.ok


def test_cjk_substring_overlap_zh():
    a = ix.analyze_keywords("zh-Hans", "汇率转换器", "实时汇率", "汇率,计算器,旅游")
    # 汇率 appears inside the title/subtitle -> overlap; others do not.
    assert "汇率" in a.overlaps_title_subtitle
    assert "计算器" not in a.overlaps_title_subtitle


def test_thai_substring_overlap_th():
    # Thai is spaceless: 'แปลงสกุลเงิน' in the title must be caught as an overlap,
    # and 'zh-Hant' (Traditional Chinese) must still resolve to CJK substring mode.
    a = ix.analyze_keywords("th", "แปลงสกุลเงิน", "อัตราแลกเปลี่ยน", "แปลงสกุลเงิน,เงิน,ท่องเที่ยว")
    assert "แปลงสกุลเงิน" in a.overlaps_title_subtitle
    assert a.multiword == []  # spaceless: never flag multiword
    assert ix.is_substring_indexed("zh-Hant")


def test_no_overstem_false_positive_ru():
    # Russian Snowball collapses 'иена' -> 'и', which must NOT match the
    # conjunction 'и' in the subtitle.
    a = ix.analyze_keywords(
        "ru",
        "Waverate: Конвертер валют",
        "Курсы онлайн и офлайн, графики",
        "иена,доллар,евро",
    )
    assert "иена" not in a.overlaps_title_subtitle
    assert a.internal_duplicates == []


def test_clean_field_ok():
    a = ix.analyze_keywords(
        "en-US",
        "Waverate: Currency Converter",
        "Calculator, Exchange & Offline",
        "rate,money,chart,history,foreign,travel",
    )
    assert a.ok
    assert a.issues() == []
