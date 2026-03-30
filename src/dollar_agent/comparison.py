from __future__ import annotations

from datetime import UTC, datetime

from dollar_agent.models import MarketOpportunity, MarketSnapshot, RateObservation


def build_market_snapshot(observations: list[RateObservation]) -> MarketSnapshot:
    if not observations:
        raise ValueError("at least one observation is required")

    # Best buy is the highest bank buy rate for users selling USD to the bank.
    best_buy_observation = max(observations, key=lambda observation: observation.buy_rate)
    # Best sell is the lowest bank sell rate for users buying USD from the bank.
    best_sell_observation = min(observations, key=lambda observation: observation.sell_rate)

    return MarketSnapshot(
        best_buy=MarketOpportunity(kind="best_buy", observation=best_buy_observation),
        best_sell=MarketOpportunity(kind="best_sell", observation=best_sell_observation),
        generated_at=datetime.now(UTC),
        observation_count=len(observations),
    )
