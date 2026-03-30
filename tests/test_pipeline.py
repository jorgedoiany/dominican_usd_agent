from datetime import UTC, datetime

from dollar_agent.models import RateObservation
from dollar_agent.pipeline import run_collection_cycle_resilient
from dollar_agent.storage import ObservationStore


class OkSource:
    def fetch_rates(self) -> list[RateObservation]:
        return [
            RateObservation(
                source_name="Banco OK",
                buy_rate="58.20",
                sell_rate="58.90",
                observed_at=datetime(2026, 3, 30, 12, 0, tzinfo=UTC),
            )
        ]


class FailingSource:
    def fetch_rates(self) -> list[RateObservation]:
        raise RuntimeError("temporary upstream error")


def test_run_collection_cycle_resilient_continues_on_source_failure(tmp_path) -> None:
    store = ObservationStore(tmp_path / "rates.sqlite3")
    store.initialize()

    observations, snapshot, errors = run_collection_cycle_resilient([OkSource(), FailingSource()], store)

    assert len(observations) == 1
    assert snapshot is not None
    assert snapshot.best_buy.observation.source_name == "Banco OK"
    assert len(errors) == 1
    assert errors[0].source_name == "FailingSource"

    history = store.list_history()
    assert len(history) == 1