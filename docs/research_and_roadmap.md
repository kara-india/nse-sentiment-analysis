# Research design: predicting the market reaction to Regulation 30 news

## Executive recommendation

Start with an LLM as a filing-to-facts extractor, then estimate price impact with a leakage-safe historical event study. Do not ask the LLM to invent a probability that a stock will rise. Event labels such as acquisition, dividend, order win or earnings do not have a stable bullish meaning by themselves. The model must know economic direction, novelty, transaction role, size versus issuer, financing/conditions, consensus surprise, and the state of the stock and market before disclosure.

The initial target should be positive abnormal return over clearly defined windows, not raw price direction. For intraday use, ultimately produce next-session open-to-close and 09:15–10:00 outcomes after costs.

## Evidence from Indian-market studies

- Kumar (2017), *New evidence on stock market reaction to dividend announcements in India*, examines 2012–2014 and reports dividend increases associated with price increases while decreases are associated with decreases; unchanged dividends have insignificant negative returns. The delta versus issuer history matters, not merely the word dividend. https://doi.org/10.1016/j.ribaf.2016.09.009
- Chatterjee & Dutta (2017), *Price Behaviour Around Dividend Announcements in the Indian Equity Market*, finds cash dividends do not necessarily create abnormal returns. https://doi.org/10.1177/0972150916668609
- Chatterjee, Dutta & Basu (2021), 3,671 cash-dividend announcements (2012–2019), reports immediate abnormal returns and studies determinants. https://doi.org/10.1177/09721509211052126
- A BSE 500 study of 332 dividend announcements in 2019–2020 reports that the pandemic regime changed dividend response; it also finds pre-announcement run-up and post-announcement profit-taking in the pre-pandemic sample. https://doi.org/10.1016/j.apmrv.2021.09.002
- Rani, Yadav & Jain (2013), a sample of 623 Indian acquisitions (2003–2008), reports positive short-run abnormal returns for acquirers in that sample. This does not imply every acquisition is accretive; purchase price, financing, dilution, related-party status, approvals and integration risks are essential. https://doi.org/10.1177/0972262912469558

These papers motivate hypotheses, not hard-coded trading rules. Estimates must be rebuilt on point-in-time data and stratified by regime, industry, size and event subtype.

## Features to capture

### 1. Event semantics and novelty

- Exact subtype: acquisition announcement/completion/termination, stake purchase, divestiture, merger/demerger, order win/LOI/framework agreement, capacity expansion, USFDA approval/observation/warning/import alert, credit rating upgrade/downgrade/watch, pledge creation/release, buyback, dividend, quarterly results.
- Economic direction, transaction role (acquirer/target/seller/issuer), and novelty (new/update/rumour confirmation/routine).
- Filing time relative to continuous market, pre-open or after-close; first-public timestamp; first tradable session.
- Evidence quotes, page references, extractor confidence and schema version. Repeated exchange copies must be one canonical event, not multiple catalysts.

### 2. Event economics / materiality

- Deal/order value divided by market cap, trailing revenue, EBITDA, and average daily turnover.
- Order: firm executable vs LOI, duration, margin visibility, customer concentration, cancellation clauses, geography, repeat customer and capacity availability.
- Acquisition: price, target sales/EBITDA, valuation multiple, funding source, cash/debt/equity mix, dilution, related-party status, completion conditions, regulatory approvals, buyer-vs-target role.
- Capacity: capex, capacity increment, utilization baseline, commissioning date, funding, projected incremental sales and execution risk.
- Rating: agency, instrument, previous/new rating, outlook, rationale and watch/withdrawal distinction.
- Regulatory: approval vs observations vs warning letter vs restriction/import alert/ban, affected product/facility and revenue share.
- Pledge: pledge change in percentage points, total promoter holding, creation vs release and stated reason.
- Dividend: amount/share, change vs prior comparable dividend, pre-event yield, payout ratio, recurring vs special, cash-flow coverage and dates. Dividend yield alone is not a positive surprise.
- Earnings: EPS/revenue/EBITDA/margin vs timestamped consensus, YoY/QoQ, guidance delta, segment mix, cash flow, working capital, one-offs and commentary.

### 3. Pre-announcement market state

- 1/5/20/60-session returns and relative strength vs Nifty and sector index.
- Pre-event abnormal return and abnormal turnover over [-20,-1], [-5,-1], [-1,0] to detect leakage/run-up/crowding.
- Volatility, ATR, price vs moving averages/recent highs, volume/turnover percentiles, delivery percentage, free float, bid-ask spread and impact cost.
- Derivatives context when liquid: basis, OI, IV/skew, ban/ASM/GSM/price-band status; do not interpret OI mechanically.
- Regime: market and sector trend, India VIX, breadth, FII/DII flows, USDINR, crude/commodities and global risk-on/off. All values must be known at decision time.

### 4. Announcement and post-open context

- Filing timestamp, first-public timestamp, attachment presence, update sequence, duplicate event ID and time to next session.
- Historical same-issuer response and peer/sector response with sample count and uncertainty.
- After open: gap, 1/5/15-minute return, VWAP, relative volume, opening range, market/sector confirmation, spread/depth, circuit bands and liquidity. These are execution-time features; do not put 09:20 features in a 09:08 model.

## Event hypotheses — not deterministic labels

| Event | Potential positive evidence | False-positive / negative cases |
|---|---|---|
| Earnings | EPS/revenue/margin beat vs point-in-time consensus; guidance raised; cash conversion strong | One-offs, guidance cut, margins miss, already-priced run-up |
| Dividend | Meaningful increase vs prior; sustainable payout and cash generation | Routine unchanged dividend, special one-off, ex-date adjustment, weak coverage |
| Acquisition | Sensible price, strategic fit, accretive economics, low integration risk | Overpayment, leverage, dilution, related party, uncertain conditions |
| Order win | Firm executable value large relative to revenue, margin and duration disclosed | LOI/framework, tiny relative value, low margin, cancellation, constrained capacity |
| Capacity expansion | Large increment at high utilization, funded, near commissioning | Long gestation, low utilization, debt, delayed approvals |
| Regulatory | Approval/clearance that removes a binding restriction | 483 observations are not approvals; warning/import alert may be severe |
| Credit rating | Upgrade due to durable deleveraging and cash flow | Watch/outlook/withdrawal mistaken for upgrade |
| Promoter pledge | Material pledge release reducing encumbrance | New or increased pledge; refinancing via other leverage |

## Labels and methodology

1. Map event to first session in which full information was public. After-market filings map to next tradable session. During-session filing ideally maps to first bar after publication.
2. Label event-session close-to-close, next-session open-to-close, next-session close-to-close and 3/5-session CAR. The intraday target needs minute data.
3. Start with benchmark-adjusted returns; compare with market-model alpha/beta estimated over a pre-event estimation window (e.g. [-250,-30]) and sector-adjusted returns.
4. Adjust for splits, bonuses, rights, dividends and other corporate actions. Incorrectly adjusted prices corrupt labels.
5. Estimate event-type × direction × market-cap bucket × sector priors. Report n, median/mean abnormal return, positive rate, confidence interval and regime. Shrink small samples toward 50%.
6. Include negative/null events. Selection bias from only labelling “important-looking” news inflates measured results.
7. Handle duplicate BSE/NSE copies, overlapping events, confounding earnings/macro events and survivorship bias.
8. Use chronological walk-forward validation, purge overlapping outcome windows, and only use features available before the prediction timestamp.
9. Report precision/recall at shortlist size, Brier score, calibration, after-cost hit rate, average net return, drawdown, turnover, capacity and subgroup stability. Compare event-study, event-type majority, sentiment-only and no-trade baselines.

## Data sources

### Official/exchange sources

- NSE All Reports: daily UDiFF bhavcopy, deliverables, market activity, volatility, price bands/surveillance, bulk/block deals, short selling and security master. https://www.nseindia.in/all-reports
- BSE Information Products: market data, EOD/historical trade data, corporate announcements, results, corporate actions and reference data. Commercial licensing may be required for history/realtime feeds. https://www.bseindia.com/markets/MarketInfo/Download.aspx
- SEBI: Regulation 30 / LODR circular and disclosure requirements. https://www.sebi.gov.in/legal/circulars/jul-2023/disclosure-of-material-events-information-by-listed-entities-under-regulations-30-and-30a-of-securities-and-exchange-board-of-india-listing-obligations-and-disclosure-requirements-regulations-201-_73910.html
- Issuer filings: annual reports, results, investor presentations, XBRL and exchange PDF attachments. Retain source URLs, timestamp and raw document hash.

### Price history

- Upstox Historical Candle API: minute history documented from Jan 2022 and daily history back further; account constraints/rate limits apply. https://upstox.com/developer/api-documentation/v3/get-historical-candle-data/
- Zerodha Kite Connect: historical candles from minute to daily; paid plan required for live/historical data per current FAQ. https://kite.trade/docs/connect/v3/historical/ and https://support.zerodha.com/category/trading-and-markets/general-kite/kite-api/articles/kite-connect-api-faqs
- For research/commercial full-universe tick, order book and depth, prefer licensed NSE/BSE data vendors. Confirm algorithmic use, historical retention and redistribution rights in writing.

### Fundamentals and consensus

- Upstox Company Fundamentals suite (announced May 2026) covers profile, financial statements, ratios, shareholding and corporate actions by ISIN. Verify historical depth, coverage, timestamp semantics and subscription. https://upstox.com/developer/api-documentation/announcements/company-fundamentals-api/
- Point-in-time consensus/analyst estimates: a licensed vendor such as Bloomberg, LSEG/Refinitiv, FactSet, Capitaline/CMIE or another vendor with historic estimate snapshots. Consumer screeners may not supply point-in-time estimates or redistribution rights. If unavailable, mark earnings surprise null rather than fabricate it.
- Trendlyne product documentation describes fundamentals, ratios, estimates, insider trades, ownership, corporate events and documents. Verify access rights and snapshot history. https://trendlyne.freshdesk.com/support/solutions/articles/84000399411-what-capabilities-are-currently-available-in-the-trendlyne-mcp-server-

Use ISIN-first security master to map exchange symbols, BSE scrip IDs, tokens, name changes, mergers and delistings. Suggested low-cost MVP: NSE daily UDiFF + corporate actions + exchange filings + one broker's daily/minute candles, plus Nifty and sector benchmarks. For robust commercial operation, license complete adjusted EOD/intraday and point-in-time fundamentals/consensus data.

## Should we train ML?

Not first. Start with LLM extraction + event-study prior + rule-based execution checks. It is explainable and proves whether the historical dataset has predictive information.

When there are thousands of reasonably independent, accurately timestamped events and clean point-in-time data, train in sequence:

1. Regularised logistic regression as calibrated baseline.
2. Gradient boosting (LightGBM/CatBoost/XGBoost) for interactions/nonlinearities.
3. Optional text embeddings, only if ablation proves extra value over structured facts.
4. Calibrate probability on a later validation period and monitor drift.

Do not random-split rows. Use chronological train/validation/test, purge overlapping event windows, group mirrored issuer events, reserve an untouched out-of-time test period, and test across regimes/sectors/cap buckets. Accuracy alone does not prove profitability.

## Delivery phases

### Phase 1 — Collection foundation (existing)
- BSE/NSE announcements, normalized records, SQLite dedupe, deterministic filter, PDF first-four-page extraction and tests.
- Add trading holiday calendar, ISIN identity and first-public timestamp semantics before unattended production.

### Phase 2 — Event understanding and empirical priors (current)
- Structured LLM extraction with evidence quotes and nullable facts.
- Point-in-time market cap, revenue, sector and consensus enrichment.
- Event taxonomy, first-tradable-session mapping, abnormal returns, subtype priors and walk-forward baseline.
- Golden filing fixtures, human QA, report rationale and uncertainty.

### Phase 3 — Historical data foundation
- Backfill 3–5+ years of filings and adjusted EOD prices; add minute bars.
- ISIN/security master, corporate action adjustment, overlapping event/confounder handling.
- Fundamentals, timestamped consensus, sector/market regimes and liquidity metrics.

### Phase 4 — Baseline forecasting
- Compare event-study priors, logistic regression and gradient boosting in walk-forward tests.
- Model positive abnormal return and positive net-of-cost return separately.
- Calibration, feature ablation, drift, uncertainty and failure analysis; paper-trade only.

### Phase 5 — Pre-open/intraday confirmation
- Broker/exchange-authorized 09:08/09:10 equilibrium price and quantity, prev close, imbalance and timestamp.
- VWAP/opening range/relative volume/breadth with decision-time correctness.
- Gap/exhaustion, circuit/ASM/GSM/ban, spread/impact cost and liquidity gates.
- Broker-neutral execution interface only after validated strategy.

### Phase 6 — Production risk and operations
- Scheduled collection, exchange holiday calendar, health/stale-data alerts, retry, replay/reconciliation and audit logs.
- Human approval, exposure and daily-loss limits, position sizing, throttle and kill switch.
- Shadow mode, paper-trading review, compliance review, then only consider limited capital.

## Codex / parallel agents

Codex is useful for bounded implementation/test tasks but does not replace a quant researcher reviewing definitions and leakage. Once schemas are frozen, work can parallelise:

- Agent A: historic exchange loaders, ISIN security master, corporate action adjustment.
- Agent B: LLM extraction prompts/schema, evidence quote QA, golden filing fixtures.
- Agent C: event study, baseline models, walk-forward validation and diagnostics.
- Agent D: pre-open/broker adapter, intraday execution checks and paper-trade telemetry.
- Integrator: schema versioning, integration tests, review, end-to-end replay and risk controls.

Agents must not independently redefine event timestamps, labels or P&L methodology. Freeze these in versioned documentation and tests.

## Current implementation limits

This release adds structured event facts, OpenAI/Gemini structured adapters, scale-aware numeric features, market-adjusted outcomes, subtype priors, a chronological walk-forward baseline, metrics and CSV/Markdown exports. It does not include licensed history, a completed bulk backfill, authenticated live quotes, a calibrated ML model, or a validated live strategy. Outputs are research-only, not trade recommendations.
