# Project workflow / TODO

Status key: [x] reviewed or implemented on this research branch; [ ] pending validation or implementation.

## Research review
- [x] Review NSE-Stock-Scanner technical, intraday, probability-screen, ATR, backtest and risk-management concepts.
- [x] Review financial-sentiment-intelligence multi-source ingestion, calibration anchors, cross-run deduplication, sector propagation and rolling signals.
- [x] Review Indian Stock News FinBERT probabilities, confidence, sentiment history, emotion features and ingestion caveats.
- [x] Record licensing caveats; only FinBERT repo's MIT licence was confirmed in this review.
- [ ] Verify scanner and financial-sentiment-intelligence licences before reusing source code; verify model, news, broker and exchange-data terms.

## Feature engineering
- [x] Add technical context module: ATR, RSI, ADX, 5/20/50-session trend, realised volatility, relative volume, intraday range and distance from highs/lows (unit tests still require full CI).
- [x] Add opening-range high/low breakout features, gated by when the full range becomes observable (unit tests still require full CI).
- [ ] Add ATR-normalised stop distance and gap/exhaustion context.
- [ ] Add liquidity filters: traded value, spread, free float, impact-cost proxy, price bands, ASM/GSM, F&O ban and circuit limits.
- [x] Add source-type credibility weights and provenance fields to aggregation helper (SQLite persistence remains pending).
- [ ] Build reviewed/versioned calibration anchors; human approval required before use.
- [ ] Persist article/event × ISIN/company processed-pair keys in SQLite across runs.
- [x] Add explicit direct issuer mentions versus inferred sector/macro propagation, with propagated confidence capped.
- [x] Add rolling company sentiment: recent 6h vs preceding 18h baseline, spikes and reversals (sector-level aggregation remains pending).
- [ ] Add optional FinBERT adapter with full positive/neutral/negative probabilities, confidence margin and model version.
- [ ] Add LLM-vs-FinBERT disagreement score and human review queue.
- [ ] Build labelled Indian financial headlines and Regulation 30 benchmark set.
- [ ] Add historical open-to-high/open-to-low excursion distributions and next-session open-to-close labels.
- [ ] Add trade journal: prediction snapshot, entry/stop/target, net P&L, MAE/MFE, exit reason and slippage.

## Backtesting and evaluation
- [ ] Walk-forward ablation: event only; event + empirical prior; + technical; + corroborating news; + ML.
- [ ] Evaluate by event type, source, market cap, sector and regime.
- [ ] Evaluate calibration (Brier/reliability), shortlist precision, net returns after costs, drawdown, turnover and liquidity capacity.
- [ ] Purge overlapping event windows and prevent same issuer/event mirrors crossing splits.
- [ ] Include no-trade baseline and compare with technical-scanner baselines.
- [ ] Keep batch-relative sentiment separate from calibrated return probability.

## Intraday decision clock
- [ ] 08:45 IST: freeze eligible overnight filings and source timestamps.
- [ ] 09:08 IST: persist timestamped pre-open equilibrium price/quantity from an authorised source.
- [ ] 09:15 IST: capture opening price, volume and market/sector breadth.
- [ ] 09:30 IST: compute opening range only after the configured range has completed.
- [ ] After 09:30: optionally use VWAP, relative volume, range expansion and sector confirmation.
- [ ] At each checkpoint: apply spread, liquidity, circuit, ASM/GSM, F&O ban and exhaustion gates.

## Production
- [ ] Add scheduler, exchange holiday calendar, retries, stale-feed alerts and raw-source replay.
- [ ] Add end-to-end integration tests from source filing to watchlist row.
- [ ] Add paper-trading shadow mode and daily model/data quality report.
- [ ] Require human review, position limits, max daily loss and kill switch before any broker order placement.
