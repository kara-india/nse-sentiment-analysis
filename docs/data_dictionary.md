# Canonical data contracts

## Filing identity

Use `filing_id` for the original exchange record and `ISIN` for security identity. BSE and NSE mirrors of the same issuer disclosure must share a canonical `event_id`, while retaining both source filing IDs and URLs.

## Canonical event row

| Field | Meaning | Point-in-time constraint |
|---|---|---|
| event_id | Canonical issuer event | Stable across mirrored filings |
| isin | Security ISIN | Resolve via effective-dated security master |
| symbol | Exchange display symbol | Effective-dated, not permanent identity |
| filing_timestamp_ist | First public timestamp | Preserve source exchange timestamp |
| first_tradable_session | First session full information was public | After-close filing maps to next session |
| event_type | Controlled event taxonomy | Versioned schema |
| event_direction | Positive/negative/mixed/unclear business economics | Not predicted stock return |
| novelty | New/update/routine/rumour confirmation | Repeated updates are not fresh independent catalysts |
| transaction_role | Acquirer/target/seller/issuer etc. | Critical for M&A response |
| amount_inr_cr | Reported amount normalized to INR crore | Preserve raw amount/currency/rate/date |
| market_cap_cr | Market cap immediately before event | Never use future market cap |
| ttm_revenue_cr | Latest publicly known TTM revenue | Must be available before event |
| consensus_snapshot_id | Historical estimates | Snapshot timestamp earlier than filing |
| extraction_model/version | LLM and schema versions | Reproducibility |
| evidence_quotes | Filing excerpts and source page | Traceability |

## Label row

- `event_session_abnormal_return`: previous unaffected close to event-session close, less benchmark return.
- `next_session_open_to_close`: execution-aligned next-session intraday outcome.
- `next_session_close_to_close`: previous close to next-session close abnormal return.
- `car_3d` / `car_5d`: longer research horizons.
- `net_return_after_costs`: return after brokerage, taxes, spread, impact and slippage.

Every label retains benchmark, price source, corporate-action adjustment version, calculation code version and data availability timestamp.
