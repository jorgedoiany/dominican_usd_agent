"""Source adapters for exchange-rate collection."""

from dollar_agent.sources.base import RateSource
from dollar_agent.sources.banreservas import BanreservasRateSource
from dollar_agent.sources.bhd import BhdRateSource
from dollar_agent.sources.json_file import JsonFileRateSource


def build_default_sources() -> list[RateSource]:
	return [BanreservasRateSource(), BhdRateSource()]


__all__ = ["BanreservasRateSource", "BhdRateSource", "JsonFileRateSource", "build_default_sources"]
