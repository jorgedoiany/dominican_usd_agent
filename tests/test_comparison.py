from decimal import Decimal

from dollar_agent.comparison import build_market_snapshot
from dollar_agent.models import RateObservation


def test_build_market_snapshot_uses_highest_buy_and_lowest_sell() -> None:
    observations = [
        RateObservation(source_name="Banco A", buy_rate="58.10", sell_rate="58.80"),
        RateObservation(source_name="Banco B", buy_rate="58.25", sell_rate="58.75"),
        RateObservation(source_name="Banco C", buy_rate="58.05", sell_rate="58.70"),
    ]

    snapshot = build_market_snapshot(observations)

    assert snapshot.best_buy.observation.source_name == "Banco B"
    assert snapshot.best_buy.observation.buy_rate == Decimal("58.25")
    assert snapshot.best_sell.observation.source_name == "Banco C"
    assert snapshot.best_sell.observation.sell_rate == Decimal("58.70")
