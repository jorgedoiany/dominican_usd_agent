# Dollar Agent

Base Python project for monitoring USD exchange rates published by Dominican Republic financial institutions.

## Current Scope

- Normalize USD/DOP buy and sell rates into a consistent schema.
- Collect live USD/DOP rates from Banreservas using an official public page.
- Persist historical observations in SQLite.
- Compare current observations to find the best buy and best sell opportunities.
- Generate a simple daily baseline forecast from historical data.
- Prepare the codebase for official bank-specific source adapters.

## Project Layout

- `src/dollar_agent/models.py`: domain models and validation.
- `src/dollar_agent/storage.py`: SQLite persistence layer.
- `src/dollar_agent/comparison.py`: current market comparison logic.
- `src/dollar_agent/forecasting.py`: baseline one-day forecast.
- `src/dollar_agent/pipeline.py`: orchestration helpers.
- `src/dollar_agent/sources/`: source adapter contracts, Banreservas adapter, and local JSON source.
- `tests/`: focused tests for comparison, persistence, and forecasting.

## Quick Start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .[dev]
pytest
dollar-agent collect-banreservas
dollar-agent collect-bhd
dollar-agent collect-all
dollar-agent compare-latest
dollar-agent check-stale --stale-after-minutes 30
```

## Current Limitations

- Banreservas and BHD are integrated as live official sources.
- The forecast is a conservative baseline, not a production-grade model.
- Alerts and schedulers are not implemented yet.

## Next Recommended Steps

1. Add official source adapters for additional Dominican commercial banks.
2. Schedule periodic ingestion and stale-source checks.
3. Upgrade forecasting once the historical series has enough depth.
