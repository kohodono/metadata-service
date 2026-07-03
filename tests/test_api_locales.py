from aso import api
def test_locale_options_marks_current_and_initial(monkeypatch):
    metadata = {
        "en-US": {"name": "WaveRate", "subtitle": "Currency Converter", "keywords": "rates"},
        "it": {},
    }
    monkeypatch.setattr(api, "resolve_proposal_locales", lambda app, current: ["en-US", "it"])

    result = api._locale_options(api.load_app("waverate"), metadata)

    assert result == [
        {"locale": "en-US", "has_metadata": True, "is_initial": False},
        {"locale": "it", "has_metadata": False, "is_initial": True},
    ]


def test_api_locales_uses_startup_cache(monkeypatch):
    rows = [{"locale": "it", "has_metadata": False, "is_initial": True}]
    monkeypatch.setitem(
        api._RUN_OPTIONS_CACHE,
        "waverate",
        {
            "versions": [{"version": "1.2.3", "state": "READY_FOR_SALE", "id": "v1"}],
            "latest_version": "1.2.3",
            "locales_by_version": {"1.2.3": rows},
        },
    )

    assert api.api_versions("waverate")["versions"][0]["version"] == "1.2.3"
    assert api.api_locales("waverate", "1.2.3") == {"locales": rows}
