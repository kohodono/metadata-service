import json

from aso.agent.inventory import build_inventory_from_json
from aso.engine.features import FeatureInventory, load_manual_inventory


def test_build_inventory_from_json_parses_fields():
    data = {
        "core": "currency converter with live & offline rates",
        "ships": ["offline mode", "calculator"],
        "off_limits": ["crypto / bitcoin", "currency exchange service"],
        "seed_hints": ["currency converter", "exchange rate"],
        "evidence": {"offline mode": "OfflineStore.swift"},
    }
    inv = build_inventory_from_json(data, source_files_scanned=32)
    assert inv.core.startswith("currency converter")
    assert inv.ships == ["offline mode", "calculator"]
    assert "crypto / bitcoin" in inv.off_limits
    assert inv.seed_hints == ["currency converter", "exchange rate"]
    assert inv.source_files_scanned == 32


def test_feature_inventory_json_round_trip():
    inv = FeatureInventory(
        core="converter", ships=["calculator"], off_limits=["forex"],
        seed_hints=["rate"], evidence={"calculator": "Calc.swift"}, source_files_scanned=5,
    )
    again = FeatureInventory.from_json(inv.as_json())
    assert again == inv


def test_as_prompt_block_includes_core_ships_offlimits():
    block = FeatureInventory(
        core="currency converter", ships=["offline mode"], off_limits=["crypto / bitcoin"]
    ).as_prompt_block()
    assert "currency converter" in block
    assert "offline mode" in block
    assert "crypto / bitcoin" in block
    assert "Core category" in block


def test_load_manual_inventory_reads_file(tmp_path):
    p = tmp_path / "f.json"
    p.write_text(json.dumps({"_comment": "x", "core": "converter", "ships": ["calc"], "off_limits": ["crypto"]}))
    inv = load_manual_inventory(p)
    assert inv is not None
    assert inv.core == "converter" and inv.ships == ["calc"] and inv.off_limits == ["crypto"]


def test_load_manual_inventory_missing_or_bad_returns_none(tmp_path):
    assert load_manual_inventory(tmp_path / "nope.json") is None
    bad = tmp_path / "bad.json"
    bad.write_text("{not json")
    assert load_manual_inventory(bad) is None
