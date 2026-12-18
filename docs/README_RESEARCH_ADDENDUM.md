# NSE/BSE Market Sentiment & Event-Study Engine

Python pipeline for collecting Indian listed-company disclosures, extracting event facts, computing historical abnormal-return priors, and evaluating catalysts with leakage-safe walk-forward tests.

See the full project files and research guide in the Phase 2 package delivered with this task.


## Research extensions from external reference projects

This repository also includes a review of three public reference projects: the NSE stock scanner, financial sentiment intelligence pipeline, and Indian Stock News FinBERT analysis. The reusable ideas and implementation caveats are documented in [`docs/research_patterns.md`](docs/research_patterns.md) and tracked in [`TODO.md`](TODO.md).

New optional research modules on branch `research-patterns-scanner-sentiment`:
- `technical_features.py`: ATR, RSI, ADX, trend, realised volatility, relative volume, and opening-range context.
- `sentiment_aggregation.py`: source credibility, anchor-relative calibration, cross-source company deduplication, conservative sector propagation and rolling sentiment spikes/reversals.

These are research features, not standalone trading signals or calibrated return probabilities. See the tests in `tests/test_research_features.py`.
