from aso.clients.applyra_client import _extract_rows, _normalize_keyword_row


def test_extract_rows_handles_nested_niche_payload_shapes():
    payload = {
        "clusters": [
            {
                "name": "General Currency Conversion",
                "keywords": [
                    {"name": "currency converter", "trafficScore": 75, "difficultyScore": 79},
                    {"name": "exchange rate", "trafficScore": 55, "difficultyScore": 56},
                ],
            }
        ]
    }

    assert _extract_rows(payload) == payload["clusters"][0]["keywords"]


def test_normalize_keyword_row_maps_applyra_scores():
    row = {
        "keyword": "travel exchange rates",
        "difficulty_score": 31,
        "traffic_score": 68,
        "kei": {"score": 2.19, "level": "excellent"},
    }

    assert _normalize_keyword_row(row) == {
        "keyword": "travel exchange rates",
        "difficulty": 31,
        "traffic": 68,
        "kei": 2.19,
        "kei_level": "excellent",
    }


def test_normalize_keyword_row_maps_live_niches_camel_case_scores():
    row = {"name": "currency converter", "trafficScore": 75, "difficultyScore": 79}

    assert _normalize_keyword_row(row) == {
        "keyword": "currency converter",
        "difficulty": 79,
        "traffic": 75,
        "kei": 0.95,
        "kei_level": None,
    }
