from datetime import UTC, datetime
from decimal import Decimal

from dollar_agent.sources.bhd import BhdRateSource


def test_parse_payload_extracts_usd_rates() -> None:
    payload = {
        "data": {
            "attributes": {
                "updatedAt": "2026-03-30T15:44:35.304Z",
                "exchangeRates": [
                    {"currency": "EUR", "buyingRate": 66, "sellingRate": 72.65},
                    {"currency": "USD", "buyingRate": 58.3, "sellingRate": 61.8},
                ],
            }
        }
    }
    source = BhdRateSource()
    observation = source._parse_payload(payload, datetime(2026, 3, 30, 16, 0, tzinfo=UTC))

    assert observation.source_name == "BHD"
    assert observation.buy_rate == Decimal("58.3")
    assert observation.sell_rate == Decimal("61.8")
    assert observation.retrieval_method == "official_api"


def test_parse_payload_raises_when_usd_is_missing() -> None:
    payload = {
        "data": {
            "attributes": {
                "exchangeRates": [{"currency": "EUR", "buyingRate": 66, "sellingRate": 72.65}],
            }
        }
    }
    source = BhdRateSource()

    try:
        source._parse_payload(payload, datetime(2026, 3, 30, 16, 0, tzinfo=UTC))
        assert False, "Expected ValueError when USD row is missing"
    except ValueError as exc:
        assert "USD row" in str(exc)