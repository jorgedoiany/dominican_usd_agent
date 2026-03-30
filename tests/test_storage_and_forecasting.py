from datetime import UTC, datetime, timedelta
from decimal import Decimal

from dollar_agent.forecasting import forecast_next_day
from dollar_agent.models import RateObservation
from dollar_agent.storage import ObservationStore


def test_store_round_trip(tmp_path) -> None:
    store = ObservationStore(tmp_path / "rates.sqlite3")
    store.initialize()
    observation = RateObservation(
        source_name="Banco Demo",
        buy_rate="58.10",
        sell_rate="58.90",
        retrieval_method="test",
    )

    store.save([observation])
    history = store.list_history(source_name="Banco Demo")

    assert len(history) == 1
    assert history[0].source_name == "Banco Demo"
    assert history[0].buy_rate == Decimal("58.10")


def test_forecast_next_day_returns_baseline_range() -> None:
    base_time = datetime(2026, 3, 28, 12, 0, tzinfo=UTC)
    history = [
        RateObservation(source_name="Banco Demo", buy_rate="58.00", sell_rate="58.80", observed_at=base_time),
        RateObservation(
            source_name="Banco Demo",
            buy_rate="58.10",
            sell_rate="58.90",
            observed_at=base_time + timedelta(days=1),
        ),
        RateObservation(
            source_name="Banco Demo",
            buy_rate="58.20",
            sell_rate="59.00",
            observed_at=base_time + timedelta(days=2),
        ),
    ]

    forecasts = forecast_next_day(history)

    assert len(forecasts) == 1
    assert forecasts[0].predicted_buy == Decimal("58.30")
    assert forecasts[0].predicted_sell == Decimal("59.10")