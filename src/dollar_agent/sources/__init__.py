"""Source adapters for exchange-rate collection."""

from dollar_agent.sources.base import RateSource
from dollar_agent.sources.banreservas import BanreservasRateSource
from dollar_agent.sources.json_file import JsonFileRateSource


def build_default_sources() -> list[RateSource]:
	return [BanreservasRateSource()]


__all__ = ["BanreservasRateSource", "JsonFileRateSource", "build_default_sources"]
