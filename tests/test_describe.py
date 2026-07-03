from aso.agent.describe import DESCRIPTION_LIMIT, build_description
from aso.legal import PRIVACY_URL, TERMS_URL
from aso.engine.features import FeatureInventory

SHIPPING = FeatureInventory(ships=["offline mode", "calculator"], off_limits=[])


def test_build_description_parses_body_and_why():
    data = {
        "locale": "it",
        "description": {
            "body": "Converti valute al volo.\nPer viaggi e uso quotidiano.\n\n• 160+ valute\n• Grafici",
            "why": ["adattato per il **mercato italiano**", "esempi con euro"],
        },
    }
    d = build_description("it", data, SHIPPING)
    assert d.locale == "it"
    assert d.body.startswith("Converti valute al volo.")
    assert d.why == ["adattato per il **mercato italiano**", "esempi con euro"]


def test_legal_block_appended_exactly_once():
    data = {"description": {"body": "Hook.\n\n• one\n• two\n\nCTA."}}
    d = build_description("it", data, SHIPPING)
    assert d.full.count(TERMS_URL) == 1
    assert d.full.count(PRIVACY_URL) == 1
    assert d.full.endswith(PRIVACY_URL)
    # body precedes the legal block, separated by a blank line
    assert d.full.startswith("Hook.")


# Honesty of the (non-indexed) description is now the describe agent's job grounded in
# the feature inventory — there is no regex post-check on Description anymore.


def test_length_cap_marks_over_limit():
    long_body = "word " * (DESCRIPTION_LIMIT // 2)  # well over 4000 chars
    d = build_description("en-US", {"description": {"body": long_body}}, SHIPPING)
    assert d.length > DESCRIPTION_LIMIT
    assert d.within_limit is False


def test_within_limit_for_normal_body():
    d = build_description("en-US", {"description": {"body": "Short and sweet."}}, SHIPPING)
    assert d.within_limit is True
