from __future__ import annotations

from typing import Protocol

from dollar_agent.models import RateObservation


class RateSource(Protocol):
    def fetch_rates(self) -> list[RateObservation]:
        ...
