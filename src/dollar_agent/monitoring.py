from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from dollar_agent.models import RateObservation


@dataclass(slots=True)
class SourceFreshness:
    source_name: str
    latest_observed_at: datetime
    age_minutes: float
    stale: bool


def evaluate_source_freshness(
    observations: list[RateObservation],
    stale_after_minutes: int,
    now: datetime | None = None,
) -> list[SourceFreshness]:
    reference_time = now.astimezone(UTC) if now is not None else datetime.now(UTC)
    stale_after = timedelta(minutes=stale_after_minutes)

    report: list[SourceFreshness] = []
    for observation in observations:
        age = reference_time - observation.observed_at
        report.append(
            SourceFreshness(
                source_name=observation.source_name,
                latest_observed_at=observation.observed_at,
                age_minutes=age.total_seconds() / 60.0,
                stale=age > stale_after,
            )
        )

    return sorted(report, key=lambda item: item.source_name)