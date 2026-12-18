# NSE/BSE Market Sentiment & Event-Study Engine

Python 3.11+ pipeline for collecting Indian listed-company disclosures, extracting structured event facts, estimating historical post-announcement abnormal-return priors, and validating candidate ranking with leakage-safe walk-forward backtests.

## Features

- BSE/NSE corporate announcement collection and SQLite deduplication.
- PDF extraction and strict OpenAI/Gemini Pydantic structured output.
- Event taxonomy and scale-aware features (deal size vs market cap/revenue/turnover; earnings surprise; dividend change; regulatory severity; promoter pledge changes).
- Historical market-adjusted event study and conditional empirical priors.
- Explainable catalyst score; missing history remains unknown, not bullish.
- Chronological walk-forward baseline and evaluation metrics.
- Research notes on event study evidence, point-in-time data, leakage controls, data providers, and phased development.

## Setup and tests

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
pytest -q
```

No credentials or live market connection are needed for the unit tests.

## Research workflows

```bash
python main.py --mode event-study --prices data/sample/prices.csv --events data/sample/events.csv --horizon 1
python main.py --mode backtest --prices data/sample/prices.csv --events data/sample/events.csv --horizon 1
```

See `docs/research_and_roadmap.md` and `docs/data_dictionary.md` for feature hypotheses, Indian event-study literature, data sourcing, event/label definitions, ML criteria, and the production roadmap.

> Research software only. Historical event correlations are not guaranteed predictors. Validate with point-in-time data, adjusted prices, transaction costs, liquidity constraints, paper trading and human oversight.
