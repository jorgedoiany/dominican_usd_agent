from __future__ import annotations

from collections import defaultdict
from datetime import UTC, datetime, timedelta
from decimal import Decimal

from dollar_agent.models import ForecastRange, RateObservation


def forecast_next_day(observations: list[RateObservation]) -> list[ForecastRange]:
    grouped: dict[str, list[RateObservation]] = defaultdict(list)
    for observation in observations:
        grouped[observation.source_name].append(observation)

    forecasts: list[ForecastRange] = []
    for source_name, history in grouped.items():
        ordered = sorted(history, key=lambda item: item.observed_at)
        if len(ordered) < 2:
            continue

        buy_deltas = [current.buy_rate - previous.buy_rate for previous, current in zip(ordered, ordered[1:])]
        sell_deltas = [current.sell_rate - previous.sell_rate for previous, current in zip(ordered, ordered[1:])]
        avg_buy_delta = sum(buy_deltas, start=Decimal("0")) / Decimal(len(buy_deltas))
        avg_sell_delta = sum(sell_deltas, start=Decimal("0")) / Decimal(len(sell_deltas))
        buy_band = _mean_absolute_delta(buy_deltas)
        sell_band = _mean_absolute_delta(sell_deltas)
        latest = ordered[-1]
        target_date = latest.observed_at.astimezone(UTC) + timedelta(days=1)
        predicted_buy = latest.buy_rate + avg_buy_delta
        predicted_sell = latest.sell_rate + avg_sell_delta

        forecasts.append(
            ForecastRange(
                source_name=source_name,
                target_date=target_date,
                predicted_buy=predicted_buy,
                predicted_sell=predicted_sell,
                low_buy=predicted_buy - buy_band,
                high_buy=predicted_buy + buy_band,
                low_sell=predicted_sell - sell_band,
                high_sell=predicted_sell + sell_band,
                confidence_note=(
                    "Baseline one-day forecast using the average sequential change; confidence is limited and depends on source stability."
                ),
            )
        )

    return forecasts


def _mean_absolute_delta(values: list[Decimal]) -> Decimal:
    if not values:
        return Decimal("0")
    total = sum((abs(value) for value in values), start=Decimal("0"))
    return total / Decimal(len(values))
