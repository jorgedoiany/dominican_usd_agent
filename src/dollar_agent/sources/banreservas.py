from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal, InvalidOperation
import re

import httpx
from bs4 import BeautifulSoup

from dollar_agent.models import RateObservation


@dataclass(slots=True)
class BanreservasRateSource:
    primary_url: str = "https://www.banreservas.com/calculadoras/"
    fallback_url: str = "https://www.banreservas.com/"
    timeout_seconds: float = 15.0

    def fetch_rates(self) -> list[RateObservation]:
        retrieval_time = datetime.now(UTC)
        primary_response = self._get(self.primary_url)
        primary_observation = self._parse_html(primary_response.text, self.primary_url, retrieval_time)
        if primary_observation is not None:
            return [primary_observation]

        fallback_response = self._get(self.fallback_url)
        fallback_observation = self._parse_html(fallback_response.text, self.fallback_url, retrieval_time)
        if fallback_observation is not None:
            return [fallback_observation]

        raise ValueError("Banreservas USD/DOP rates were not found in the primary or fallback page")

    def _get(self, url: str) -> httpx.Response:
        with httpx.Client(
            follow_redirects=True,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36"
                )
            },
            timeout=self.timeout_seconds,
        ) as client:
            response = client.get(url)
            response.raise_for_status()
            return response

    def _parse_html(
        self,
        html: str,
        source_url: str,
        retrieval_time: datetime,
    ) -> RateObservation | None:
        soup = BeautifulSoup(html, "html.parser")
        for container in soup.select("div.tasacambio-container") or [soup]:
            buy_rate = self._extract_rate(container, ".tasacambio-compraUS")
            sell_rate = self._extract_rate(container, ".tasacambio-ventaUS")
            if buy_rate is None or sell_rate is None:
                continue
            return RateObservation(
                source_name="Banreservas",
                buy_rate=buy_rate,
                sell_rate=sell_rate,
                observed_at=retrieval_time,
                retrieved_at=retrieval_time,
                retrieval_method="official_html",
                source_url=source_url,
            )
        return None

    @staticmethod
    def _extract_rate(node: BeautifulSoup, selector: str) -> Decimal | None:
        element = node.select_one(selector)
        if element is None:
            return None
        match = re.search(r"\d+(?:\.\d+)?", element.get_text(" ", strip=True))
        if match is None:
            return None
        try:
            return Decimal(match.group(0))
        except InvalidOperation:
            return None