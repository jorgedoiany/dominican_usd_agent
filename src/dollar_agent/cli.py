from __future__ import annotations

import argparse
from pathlib import Path

from dollar_agent.comparison import build_market_snapshot
from dollar_agent.forecasting import forecast_next_day
from dollar_agent.pipeline import run_collection_cycle
from dollar_agent.sources.banreservas import BanreservasRateSource
from dollar_agent.sources.json_file import JsonFileRateSource
from dollar_agent.storage import ObservationStore


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="dollar-agent")
    parser.add_argument("--db", default="data/dollar_agent.sqlite3", help="SQLite database path")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init_db = subparsers.add_parser("init-db", help="Initialize the SQLite database")
    init_db.set_defaults(handler=handle_init_db)

    ingest = subparsers.add_parser("ingest-json", help="Ingest observations from a local JSON file")
    ingest.add_argument("path", help="Path to the JSON file")
    ingest.set_defaults(handler=handle_ingest_json)

    collect_banreservas = subparsers.add_parser(
        "collect-banreservas",
        help="Fetch the current Banreservas USD/DOP rates and store them",
    )
    collect_banreservas.set_defaults(handler=handle_collect_banreservas)

    compare = subparsers.add_parser("compare", help="Compare the latest observations in a JSON file")
    compare.add_argument("path", help="Path to the JSON file")
    compare.set_defaults(handler=handle_compare)

    forecast = subparsers.add_parser("forecast", help="Forecast one day ahead from stored history")
    forecast.add_argument("--source", default=None, help="Optional source name filter")
    forecast.set_defaults(handler=handle_forecast)

    return parser


def handle_init_db(args: argparse.Namespace) -> int:
    store = ObservationStore(Path(args.db))
    store.initialize()
    print(f"initialized database at {args.db}")
    return 0


def handle_ingest_json(args: argparse.Namespace) -> int:
    store = ObservationStore(Path(args.db))
    store.initialize()
    observations = JsonFileRateSource(Path(args.path)).fetch_rates()
    store.save(observations)
    print(f"ingested {len(observations)} observations")
    return 0


def handle_collect_banreservas(args: argparse.Namespace) -> int:
    store = ObservationStore(Path(args.db))
    store.initialize()
    observations, snapshot = run_collection_cycle([BanreservasRateSource()], store)
    if snapshot is None:
        print("no observations collected")
        return 1
    print(f"ingested {len(observations)} observations from Banreservas")
    print(f"best buy: {snapshot.best_buy.observation.source_name} @ {snapshot.best_buy.observation.buy_rate}")
    print(f"best sell: {snapshot.best_sell.observation.source_name} @ {snapshot.best_sell.observation.sell_rate}")
    return 0


def handle_compare(args: argparse.Namespace) -> int:
    observations = JsonFileRateSource(Path(args.path)).fetch_rates()
    snapshot = build_market_snapshot(observations)
    print(f"best buy: {snapshot.best_buy.observation.source_name} @ {snapshot.best_buy.observation.buy_rate}")
    print(f"best sell: {snapshot.best_sell.observation.source_name} @ {snapshot.best_sell.observation.sell_rate}")
    return 0


def handle_forecast(args: argparse.Namespace) -> int:
    store = ObservationStore(Path(args.db))
    forecasts = forecast_next_day(store.list_history(source_name=args.source))
    for forecast in forecasts:
        print(
            f"{forecast.source_name}: buy {forecast.predicted_buy} [{forecast.low_buy}, {forecast.high_buy}] "
            f"sell {forecast.predicted_sell} [{forecast.low_sell}, {forecast.high_sell}]"
        )
    return 0


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.handler(args)


if __name__ == "__main__":
    raise SystemExit(main())
