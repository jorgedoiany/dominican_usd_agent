from datetime import UTC, datetime, timedelta

from dollar_agent.models import RateObservation
from dollar_agent.monitoring import evaluate_source_freshness
from dollar_agent.storage import ObservationStore


def test_list_latest_by_source_returns_only_newest_rows(tmp_path) -> None:
    store = ObservationStore(tmp_path / "rates.sqlite3")
    store.initialize()
    base = datetime(2026, 3, 30, 12, 0, tzinfo=UTC)
    store.save(
        [
            RateObservation(source_name="Banco A", buy_rate="58.00", sell_rate="58.80", observed_at=base),
            RateObservation(
                source_name="Banco A",
                buy_rate="58.10",
                sell_rate="58.90",
                observed_at=base + timedelta(minutes=10),
            ),
            RateObservation(source_name="Banco B", buy_rate="57.90", sell_rate="58.70", observed_at=base),
        ]
    )

    latest = store.list_latest_by_source()

    assert len(latest) == 2
    by_source = {item.source_name: item for item in latest}
    assert str(by_source["Banco A"].buy_rate) == "58.10"
    assert str(by_source["Banco B"].buy_rate) == "57.90"


def test_evaluate_source_freshness_marks_stale_sources() -> None:
    now = datetime(2026, 3, 30, 13, 0, tzinfo=UTC)
    latest = [
        RateObservation(
            source_name="Banco Fresco",
            buy_rate="58.20",
            sell_rate="59.00",
            observed_at=now - timedelta(minutes=10),
        ),
        RateObservation(
            source_name="Banco Viejo",
            buy_rate="58.00",
            sell_rate="58.80",
            observed_at=now - timedelta(minutes=70),
        ),
    ]

    report = evaluate_source_freshness(latest, stale_after_minutes=30, now=now)
    by_source = {item.source_name: item for item in report}

    assert by_source["Banco Fresco"].stale is False
    assert by_source["Banco Viejo"].stale is True