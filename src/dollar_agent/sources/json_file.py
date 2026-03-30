from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from dollar_agent.models import RateObservation


class JsonFileRateSource:
    def __init__(self, path: Path) -> None:
        self.path = path

    def fetch_rates(self) -> list[RateObservation]:
        payload = json.loads(self.path.read_text())
        observations: list[RateObservation] = []
        for item in payload:
            observations.append(
                RateObservation(
                    source_name=item["source_name"],
                    buy_rate=item["buy_rate"],
                    sell_rate=item["sell_rate"],
                    observed_at=datetime.fromisoformat(item["observed_at"]),
                    retrieved_at=datetime.fromisoformat(item.get("retrieved_at", item["observed_at"])),
                    currency_pair=item.get("currency_pair", "USD/DOP"),
                    retrieval_method=item.get("retrieval_method", "json_file"),
                    source_url=item.get("source_url"),
                )
            )
        return observations
