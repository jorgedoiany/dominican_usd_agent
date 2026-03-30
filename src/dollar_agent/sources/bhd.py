from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal

import httpx

from dollar_agent.models import RateObservation


@dataclass(slots=True)
class BhdRateSource:
    api_url: str = "https://backend.bhd.com.do/api/modal-cambio-rate?populate=deep"
    timeout_seconds: float = 15.0

    def fetch_rates(self) -> list[RateObservation]:
        retrieval_time = datetime.now(UTC)
        with httpx.Client(timeout=self.timeout_seconds) as client:
            response = client.get(self.api_url)
            response.raise_for_status()
            payload = response.json()
        observation = self._parse_payload(payload, retrieval_time)
        return [observation]

    def _parse_payload(self, payload: dict, retrieval_time: datetime) -> RateObservation:
        attributes = payload.get("data", {}).get("attributes", {})
        exchange_rates = attributes.get("exchangeRates", [])
        usd_row = next((row for row in exchange_rates if row.get("currency") == "USD"), None)
        if usd_row is None:
            raise ValueError("BHD USD row was not found in exchangeRates")

        observed_at = attributes.get("updatedAt") or retrieval_time.isoformat()
        return RateObservation(
            source_name="BHD",
            buy_rate=Decimal(str(usd_row["buyingRate"])),
            sell_rate=Decimal(str(usd_row["sellingRate"])),
            observed_at=observed_at,
            retrieved_at=retrieval_time,
            retrieval_method="official_api",
            source_url=self.api_url,
        )