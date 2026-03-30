from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class AppConfig:
    database_path: Path = Path("data/dollar_agent.sqlite3")
    currency_pair: str = "USD/DOP"
    stale_after_minutes: int = 30
