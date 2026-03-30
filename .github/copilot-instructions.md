# Project Guidelines

## Scope

- This repository is for monitoring USD exchange rates published by Dominican Republic financial institutions, comparing buy and sell rates, storing historical observations, and generating forecasts and alerts.
- Favor solutions that improve source reliability, historical persistence, comparison logic, forecasting quality, and operational robustness.
- Avoid unrelated product changes unless the user explicitly requests them.

## Default Technical Direction

- Default to Python for scraping, scheduling, persistence, analysis, and forecasting unless the user requests a different stack.
- Prioritize the main Dominican commercial banks first.
- Use official bank websites, official APIs, and documented public endpoints whenever available.
- Treat unofficial aggregators only as secondary references, never as the primary source when an official source exists.

## Git Workflow

- Never work directly on `main` or `develop`.
- Before any branch work, ensure the branch starts from an updated `develop`.
- Use these branch prefixes only: `feature/`, `fix/`, `hotfix/`, `chore/`, `docs/`.
- Branch names must be in English, kebab-case, and clearly describe the work.
- If the correct target branch or branch type is unclear, ask before taking git actions.
- Never push directly to `main` or `develop`.

## Commit And PR Rules

- Use Conventional Commits for every commit and PR title.
- Format commits as `<type>(<optional-scope>): <imperative description in English>`.
- Allowed types: `feat`, `fix`, `chore`, `refactor`, `style`, `docs`, `test`, `perf`.
- Keep commits atomic.
- Pull requests must target `develop` unless the user explicitly asks for a release or urgent hotfix flow.

## Engineering Expectations

- Do not invent exchange rates, source timestamps, or forecast confidence.
- Normalize rate data into a consistent schema with source, retrieval time, currency pair, buy rate, and sell rate.
- Preserve historical data so analysis and forecasts are based on auditable time series.
- Make source adapters resilient to layout or selector changes.
- Surface uncertainty, stale sources, and missing coverage explicitly.

## Verification

- Validate source freshness, parsing correctness, and schema integrity after changes.
- When forecasting is involved, state the horizon, main signals, and confidence limitations clearly.
- Prefer measurable checks over assumptions.
