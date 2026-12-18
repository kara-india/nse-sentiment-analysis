# Research patterns incorporated into this project

## Repositories reviewed

1. [NSE-Stock-Scanner](https://github.com/deshwalmahesh/NSE-Stock-Scanner): broad NSE scanner, historical and live technical screening, intraday selection, ATR context, risk sizing, strategy backtests and trade journal. Its README explicitly lists news-based AI prediction and reinforcement learning as future work, not demonstrated existing functionality. Treat this as a technical scanner feature catalogue, not proof of predictive performance.
2. [financial-sentiment-intelligence](https://github.com/harshbokadia/financial-sentiment-intelligence): multi-source RSS/social ingestion, structured NLP extraction, anchor-based calibration, company/article cross-run deduplication, sector propagation, category credibility weights, comparative normalisation and rolling spike/reversal alerts. These are useful architecture patterns; batch-relative sentiment is not a return probability.
3. [Indian-Stock-News-Sentiment-Analysis](https://github.com/RelativelyBurberry/Indian-Stock-News-Sentiment-Analysis): Indian news collection exploration, FinBERT positive/neutral/negative outputs, confidence, compound-score conversion, NRC emotion features and stock-time visualisations. Its README discusses Groww request reverse-engineering; the repository contains an MIT licence. Avoid making an undocumented broker endpoint a production dependency.

## Adopt from NSE-Stock-Scanner

- Technical context: ATR, RSI, ADX, 5/20/50-session trend, realised volatility, relative volume, intraday range and distance from recent highs/lows.
- Opening-range high/low and breakout/breakdown features, with strict decision-time gating.
- ATR-normalised gap and expected-move context instead of fixed rupee thresholds.
- Liquidity gates: median traded value, spread, volume ratio, free float, impact-cost proxy, price bands, ASM/GSM, F&O ban and circuit restrictions.
- Historical open-to-high/open-to-low excursion distributions and next-session open-to-close outcomes. A historical frequency is not automatically a live probability.
- Risk sizing only after entry and stop are defined: quantity from permitted rupee risk divided by stop distance, capped by cash, liquidity, exposure and daily-loss limits.
- A trade journal containing predicted catalyst, pre-open gap, execution rule, realised net P&L, MAE/MFE and exit reason.
- Evaluate CPR, pivots, RSI, MACD, stochastic, Ichimoku, moving averages, Bollinger Bands, ADX, candlesticks and narrow-range breakout features via ablation; do not include all by default.

## Adopt from financial-sentiment-intelligence

- Source-type credibility: regulator/exchange > issuer filing > reputable financial media > broker research > general media > social.
- Reviewed calibration anchors spanning event type, sentiment intensity, news importance and company/sector/macro scope. Version anchors and require human approval before production use.
- Deduplicate canonical event/article × ISIN/company across BSE/NSE mirrors and daily runs; persist scored-pair keys.
- Process one article for multiple affected companies with direct/indirect flags, rationale and confidence.
- Sector/macro propagation using point-in-time sector membership and index weights, with strict caps on propagated score and confidence.
- Rolling 6-hour company/sector sentiment versus the preceding 18-hour baseline for spikes and reversals. These are context, not standalone entry triggers.
- Persist source credibility, article importance, NLP confidence, direct/propagated status and calibration version.

## Adopt from FinBERT project

- Evaluate ProsusAI/FinBERT as an independent financial polarity baseline on Indian financial headlines and Regulation 30 summaries.
- Retain all three class probabilities, confidence/margin and model version. Do not reduce the output to label-only.
- Compare LLM and FinBERT disagreement as a human-review signal.
- Consider emotion features (fear, uncertainty, optimism, etc.) only as exploratory inputs and only retain them if out-of-time return prediction improves.
- Create stock × date sentiment history, event-time plots, and sentiment dispersion diagnostics.
- Prefer official exchange filings and supported/licensed feeds. Do not rely on undocumented Groww UI APIs or reverse-engineered headers/payloads without permission and stability guarantees.

## Implementation and validation priorities

1. Add optional technical/liquidity features and unit tests using synthetic OHLCV.
2. Add source-aware sentiment aggregation with calibration anchors, deduplication and explicit sector propagation.
3. Extend canonical event schema with article/event ID, ISIN, source type, direct/indirect evidence, source credibility, anchor-set version and publication timestamp.
4. Add an optional FinBERT adapter behind a feature flag; preserve complete probability vector and model version.
5. Evaluate event-type × source × issuer-size × sector × regime and model-disagreement slices.
6. Verify point-in-time index membership/weights and sector mapping.
7. Build adjusted EOD and minute histories with corporate actions.
8. Add transaction cost, liquidity, price-band and surveillance gates.
9. Freeze decision timestamps: 08:45 event set, 09:08 pre-open snapshot, 09:15 open, 09:30 opening-range completion, then VWAP/relative-volume checkpoints.
10. Run walk-forward ablations: event only; event + empirical prior; + technical; + corroborating news; + ML.
11. Shadow/paper trade with full decision logs before broker integration.

## Licensing and reuse

The FinBERT repository includes an MIT licence (retain its notice if copying substantial code). Licence status for NSE-Stock-Scanner and financial-sentiment-intelligence was not established in this review; reuse concepts, not source code, until licences are verified. Model weights, news feeds, broker APIs and exchange data have separate terms regardless of repository code licence.

## Source links

- https://github.com/deshwalmahesh/NSE-Stock-Scanner
- https://github.com/harshbokadia/financial-sentiment-intelligence
- https://github.com/RelativelyBurberry/Indian-Stock-News-Sentiment-Analysis
