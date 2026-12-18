"""Historical event studies and conditional empirical priors.

Input price rows are daily security and benchmark closes. Outcome is market-
adjusted total price return over event session or a short horizon. Caller maps
each filing to the first tradable session after complete disclosure.
"""
from __future__ import annotations
import pandas as pd
from dataclasses import dataclass

REQUIRED_PRICE_COLUMNS = {"date", "symbol", "close", "benchmark_close"}
REQUIRED_EVENT_COLUMNS = {"event_id", "symbol", "event_date", "event_type", "event_direction"}

@dataclass(frozen=True)
class EventStudyConfig:
    horizons: tuple[int, ...] = (1, 3, 5)
    min_group_observations: int = 10
    winsorize_pct: float = 0.01


def _validate(prices: pd.DataFrame, events: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    missing_p = REQUIRED_PRICE_COLUMNS - set(prices.columns)
    missing_e = REQUIRED_EVENT_COLUMNS - set(events.columns)
    if missing_p or missing_e:
        raise ValueError(f"Missing columns: prices={sorted(missing_p)}, events={sorted(missing_e)}")
    p, e = prices.copy(), events.copy()
    p["date"] = pd.to_datetime(p["date"]).dt.tz_localize(None).dt.normalize()
    e["event_date"] = pd.to_datetime(e["event_date"]).dt.tz_localize(None).dt.normalize()
    p["close"] = pd.to_numeric(p["close"], errors="coerce")
    p["benchmark_close"] = pd.to_numeric(p["benchmark_close"], errors="coerce")
    p = p.dropna(subset=["symbol", "date", "close", "benchmark_close"])
    p = p[(p.close > 0) & (p.benchmark_close > 0)].sort_values(["symbol", "date"])
    p = p.drop_duplicates(["symbol", "date"], keep="last")
    e = e.dropna(subset=["event_id", "symbol", "event_date", "event_type"]).drop_duplicates("event_id", keep="last")
    return p, e


def build_event_outcomes(prices: pd.DataFrame, events: pd.DataFrame,
                         config: EventStudyConfig = EventStudyConfig()) -> pd.DataFrame:
    """Compute event session +1/+3/+5 session market-adjusted returns.

    ``event_date`` must be the first session when full information is public.
    Returns run from the prior session close through the close at horizon H.
    """
    p, e = _validate(prices, events)
    rows: list[dict] = []
    for symbol, group in p.groupby("symbol", sort=False):
        g = group.reset_index(drop=True)
        date_index = {d: i for i, d in enumerate(g.date)}
        for event in e[e.symbol == symbol].itertuples(index=False):
            idx = date_index.get(event.event_date)
            if idx is None or idx == 0:
                continue
            row = {"event_id": event.event_id, "symbol": symbol, "event_date": event.event_date,
                   "event_type": event.event_type, "event_direction": getattr(event, "event_direction", "UNCLEAR")}
            for h in config.horizons:
                end = idx + h - 1
                if end >= len(g):
                    row[f"abnormal_return_{h}d"] = None
                else:
                    stock = g.loc[end, "close"] / g.loc[idx - 1, "close"] - 1
                    bench = g.loc[end, "benchmark_close"] / g.loc[idx - 1, "benchmark_close"] - 1
                    row[f"abnormal_return_{h}d"] = stock - bench
            rows.append(row)
    cols = ["event_id", "symbol", "event_date", "event_type", "event_direction"] + [f"abnormal_return_{h}d" for h in config.horizons]
    return pd.DataFrame(rows, columns=cols)


def summarize_event_priors(outcomes: pd.DataFrame, *, horizon: int = 1,
                           min_observations: int = 10) -> pd.DataFrame:
    col = f"abnormal_return_{horizon}d"
    if col not in outcomes:
        raise ValueError(f"Outcome column {col!r} missing")
    valid = outcomes.dropna(subset=[col])
    cols = ["event_type", "event_direction", "n", "mean_abnormal_return", "median_abnormal_return", "positive_rate", "std_abnormal_return", "prior_reliability"]
    if valid.empty:
        return pd.DataFrame(columns=cols)
    rows = []
    for (event_type, direction), g in valid.groupby(["event_type", "event_direction"], dropna=False):
        x = g[col].astype(float).clip(lower=g[col].quantile(.01), upper=g[col].quantile(.99))
        n = int(len(x))
        rows.append({"event_type": event_type, "event_direction": direction, "n": n,
                     "mean_abnormal_return": float(x.mean()), "median_abnormal_return": float(x.median()),
                     "positive_rate": float((x > 0).mean()),
                     "std_abnormal_return": float(x.std(ddof=1)) if n > 1 else None,
                     "prior_reliability": "LOW_SAMPLE" if n < min_observations else "USABLE_SAMPLE"})
    return pd.DataFrame(rows, columns=cols).sort_values(["n", "mean_abnormal_return"], ascending=[False, False])


def attach_historical_priors(candidates: pd.DataFrame, priors: pd.DataFrame) -> pd.DataFrame:
    keys = ["event_type", "event_direction"]
    if any(k not in candidates for k in keys):
        raise ValueError("Candidates require event_type and event_direction")
    cols = keys + ["historical_n", "historical_positive_rate", "historical_mean_abnormal_return", "prior_reliability"]
    if priors.empty:
        result = candidates.copy()
        for c in cols[2:]: result[c] = None
        return result
    p = priors.rename(columns={"n": "historical_n", "positive_rate": "historical_positive_rate", "mean_abnormal_return": "historical_mean_abnormal_return"})
    return candidates.merge(p[cols], on=keys, how="left")
