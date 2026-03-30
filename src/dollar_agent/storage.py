from __future__ import annotations

import sqlite3
from pathlib import Path

from dollar_agent.models import RateObservation


SCHEMA = """
CREATE TABLE IF NOT EXISTS rate_observations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_name TEXT NOT NULL,
    currency_pair TEXT NOT NULL,
    buy_rate TEXT NOT NULL,
    sell_rate TEXT NOT NULL,
    observed_at TEXT NOT NULL,
    retrieved_at TEXT NOT NULL,
    retrieval_method TEXT NOT NULL,
    source_url TEXT
);

CREATE INDEX IF NOT EXISTS idx_rate_observations_source_time
ON rate_observations (source_name, observed_at DESC);
"""


class ObservationStore:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path
        self.database_path.parent.mkdir(parents=True, exist_ok=True)

    def initialize(self) -> None:
        with sqlite3.connect(self.database_path) as connection:
            connection.executescript(SCHEMA)

    def save(self, observations: list[RateObservation]) -> None:
        if not observations:
            return

        payload = [
            (
                observation.source_name,
                observation.currency_pair,
                str(observation.buy_rate),
                str(observation.sell_rate),
                observation.observed_at.isoformat(),
                observation.retrieved_at.isoformat(),
                observation.retrieval_method,
                observation.source_url,
            )
            for observation in observations
        ]
        with sqlite3.connect(self.database_path) as connection:
            connection.executemany(
                """
                INSERT INTO rate_observations (
                    source_name,
                    currency_pair,
                    buy_rate,
                    sell_rate,
                    observed_at,
                    retrieved_at,
                    retrieval_method,
                    source_url
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                payload,
            )

    def list_history(self, source_name: str | None = None) -> list[RateObservation]:
        query = """
            SELECT source_name, buy_rate, sell_rate, observed_at, retrieved_at, currency_pair, retrieval_method, source_url
            FROM rate_observations
        """
        params: tuple[str, ...] = ()
        if source_name:
            query += " WHERE source_name = ?"
            params = (source_name,)
        query += " ORDER BY observed_at ASC"

        with sqlite3.connect(self.database_path) as connection:
            rows = connection.execute(query, params).fetchall()

        return [
            RateObservation(
                source_name=row[0],
                buy_rate=row[1],
                sell_rate=row[2],
                observed_at=row[3],
                retrieved_at=row[4],
                currency_pair=row[5],
                retrieval_method=row[6],
                source_url=row[7],
            )
            for row in rows
        ]

    def list_latest_by_source(self) -> list[RateObservation]:
        latest_by_source: dict[str, RateObservation] = {}
        for observation in self.list_history():
            latest_by_source[observation.source_name] = observation
        return [latest_by_source[name] for name in sorted(latest_by_source)]
