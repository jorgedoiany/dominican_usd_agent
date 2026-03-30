from __future__ import annotations

import argparse
from datetime import UTC, datetime
from pathlib import Path

from dollar_agent.comparison import build_market_snapshot
from dollar_agent.forecasting import forecast_next_day
from dollar_agent.monitoring import evaluate_source_freshness
from dollar_agent.pipeline import run_collection_cycle, run_collection_cycle_resilient
from dollar_agent.sources.banreservas import BanreservasRateSource
from dollar_agent.sources.bhd import BhdRateSource
from dollar_agent.sources import build_default_sources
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

    collect_bhd = subparsers.add_parser(
        "collect-bhd",
        help="Fetch the current BHD USD/DOP rates and store them",
    )
    collect_bhd.set_defaults(handler=handle_collect_bhd)

    collect_all = subparsers.add_parser(
        "collect-all",
        help="Collect rates from all enabled official sources and store successful observations",
    )
    collect_all.set_defaults(handler=handle_collect_all)

    compare = subparsers.add_parser("compare", help="Compare the latest observations in a JSON file")
    compare.add_argument("path", help="Path to the JSON file")
    compare.set_defaults(handler=handle_compare)

    compare_latest = subparsers.add_parser(
        "compare-latest",
        help="Compare the latest stored observation per source",
    )
    compare_latest.set_defaults(handler=handle_compare_latest)

    forecast = subparsers.add_parser("forecast", help="Forecast one day ahead from stored history")
    forecast.add_argument("--source", default=None, help="Optional source name filter")
    forecast.set_defaults(handler=handle_forecast)

    stale = subparsers.add_parser("check-stale", help="Check stale sources using latest stored observations")
    stale.add_argument(
        "--stale-after-minutes",
        type=int,
        default=30,
        help="Mark a source as stale when its latest observation is older than this threshold",
    )
    stale.add_argument(
        "--fail-on-stale",
        action="store_true",
        help="Return exit code 2 if any source is stale",
    )
    stale.set_defaults(handler=handle_check_stale)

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


def handle_collect_bhd(args: argparse.Namespace) -> int:
    store = ObservationStore(Path(args.db))
    store.initialize()
    observations, snapshot = run_collection_cycle([BhdRateSource()], store)
    if snapshot is None:
        print("no observations collected")
        return 1
    print(f"ingested {len(observations)} observations from BHD")
    print(f"best buy: {snapshot.best_buy.observation.source_name} @ {snapshot.best_buy.observation.buy_rate}")
    print(f"best sell: {snapshot.best_sell.observation.source_name} @ {snapshot.best_sell.observation.sell_rate}")
    return 0


def handle_collect_all(args: argparse.Namespace) -> int:
    store = ObservationStore(Path(args.db))
    store.initialize()
    observations, snapshot, errors = run_collection_cycle_resilient(build_default_sources(), store)

    for error in errors:
        print(f"source error: {error.source_name} -> {error.error}")

    if snapshot is None:
        print("no observations collected")
        return 1

    print(f"ingested {len(observations)} observations from {snapshot.observation_count} source entries")
    print(f"best buy: {snapshot.best_buy.observation.source_name} @ {snapshot.best_buy.observation.buy_rate}")
    print(f"best sell: {snapshot.best_sell.observation.source_name} @ {snapshot.best_sell.observation.sell_rate}")
    return 0 if not errors else 2


def handle_compare(args: argparse.Namespace) -> int:
    observations = JsonFileRateSource(Path(args.path)).fetch_rates()
    snapshot = build_market_snapshot(observations)
    print(f"best buy: {snapshot.best_buy.observation.source_name} @ {snapshot.best_buy.observation.buy_rate}")
    print(f"best sell: {snapshot.best_sell.observation.source_name} @ {snapshot.best_sell.observation.sell_rate}")
    return 0


def handle_compare_latest(args: argparse.Namespace) -> int:
    store = ObservationStore(Path(args.db))
    latest = store.list_latest_by_source()
    if not latest:
        print("no observations available")
        return 1

    snapshot = build_market_snapshot(latest)
    print(f"sources considered: {snapshot.observation_count}")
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


def handle_check_stale(args: argparse.Namespace) -> int:
    store = ObservationStore(Path(args.db))
    latest = store.list_latest_by_source()
    if not latest:
        print("no observations available")
        return 1

    freshness = evaluate_source_freshness(
        latest,
        stale_after_minutes=args.stale_after_minutes,
        now=datetime.now(UTC),
    )
    any_stale = False
    for item in freshness:
        status = "STALE" if item.stale else "FRESH"
        if item.stale:
            any_stale = True
        print(
            f"{item.source_name}: {status} age={item.age_minutes:.1f}m "
            f"observed_at={item.latest_observed_at.isoformat()}"
        )

    if args.fail_on_stale and any_stale:
        return 2
    return 0


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.handler(args)


if __name__ == "__main__":
    raise SystemExit(main())
