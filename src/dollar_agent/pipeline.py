from __future__ import annotations

from dataclasses import dataclass

from dollar_agent.comparison import build_market_snapshot
from dollar_agent.forecasting import forecast_next_day
from dollar_agent.models import ForecastRange, MarketSnapshot, RateObservation
from dollar_agent.sources.base import RateSource
from dollar_agent.storage import ObservationStore


@dataclass(slots=True)
class SourceCollectionError:
    source_name: str
    error: str


def collect_observations(sources: list[RateSource]) -> list[RateObservation]:
    observations: list[RateObservation] = []
    for source in sources:
        observations.extend(source.fetch_rates())
    return observations


def run_collection_cycle(
    sources: list[RateSource],
    store: ObservationStore,
) -> tuple[list[RateObservation], MarketSnapshot | None]:
    observations = collect_observations(sources)
    if observations:
        store.save(observations)
        return observations, build_market_snapshot(observations)
    return observations, None


def run_daily_forecast(store: ObservationStore, source_name: str | None = None) -> list[ForecastRange]:
    history = store.list_history(source_name=source_name)
    return forecast_next_day(history)


def run_collection_cycle_resilient(
    sources: list[RateSource],
    store: ObservationStore,
) -> tuple[list[RateObservation], MarketSnapshot | None, list[SourceCollectionError]]:
    observations: list[RateObservation] = []
    errors: list[SourceCollectionError] = []

    for source in sources:
        source_name = source.__class__.__name__
        try:
            observations.extend(source.fetch_rates())
        except Exception as exc:  # noqa: BLE001
            errors.append(SourceCollectionError(source_name=source_name, error=str(exc)))

    if observations:
        store.save(observations)
        return observations, build_market_snapshot(observations), errors
    return observations, None, errors
