from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from decimal import Decimal


def _to_decimal(value: Decimal | float | str) -> Decimal:
    decimal_value = value if isinstance(value, Decimal) else Decimal(str(value))
    if decimal_value <= Decimal("0"):
        raise ValueError("rates must be greater than zero")
    return decimal_value


@dataclass(slots=True)
class RateObservation:
    source_name: str
    buy_rate: Decimal | float | str
    sell_rate: Decimal | float | str
    observed_at: datetime | str = field(default_factory=lambda: datetime.now(UTC))
    retrieved_at: datetime | str = field(default_factory=lambda: datetime.now(UTC))
    currency_pair: str = "USD/DOP"
    retrieval_method: str = "unknown"
    source_url: str | None = None

    def __post_init__(self) -> None:
        if not self.source_name.strip():
            raise ValueError("source_name is required")
        self.buy_rate = _to_decimal(self.buy_rate)
        self.sell_rate = _to_decimal(self.sell_rate)
        if self.buy_rate > self.sell_rate:
            raise ValueError("buy_rate cannot exceed sell_rate")
        self.observed_at = self._normalize_datetime(self.observed_at)
        self.retrieved_at = self._normalize_datetime(self.retrieved_at)

    @staticmethod
    def _normalize_datetime(value: datetime | str) -> datetime:
        if isinstance(value, str):
            value = datetime.fromisoformat(value)
        if value.tzinfo is None:
            return value.replace(tzinfo=UTC)
        return value.astimezone(UTC)


@dataclass(slots=True)
class MarketOpportunity:
    kind: str
    observation: RateObservation


@dataclass(slots=True)
class MarketSnapshot:
    best_buy: MarketOpportunity
    best_sell: MarketOpportunity
    generated_at: datetime
    observation_count: int


@dataclass(slots=True)
class ForecastRange:
    source_name: str
    target_date: datetime
    predicted_buy: Decimal
    predicted_sell: Decimal
    low_buy: Decimal
    high_buy: Decimal
    low_sell: Decimal
    high_sell: Decimal
    confidence_note: str
