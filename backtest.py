"""Chronological walk-forward baseline with strict no-lookahead rules."""
from __future__ import annotations
from pathlib import Path
import pandas as pd
from event_study import EventStudyConfig, build_event_outcomes


def walk_forward_evaluate(prices: pd.DataFrame, events: pd.DataFrame, *, horizon: int = 1,
                          min_train_events: int = 30, min_group_observations: int = 10) -> pd.DataFrame:
    """Predict matching event-type positive rate using only strictly earlier events."""
    outcomes = build_event_outcomes(prices, events, EventStudyConfig(horizons=(horizon,)))
    if outcomes.empty:
        return pd.DataFrame(columns=["event_id", "event_date", "prediction_positive_rate", "actual_abnormal_return", "actual_positive", "training_sample_size"])
    col = f"abnormal_return_{horizon}d"
    outcomes = outcomes.dropna(subset=[col]).sort_values("event_date").reset_index(drop=True)
    rows = []
    for row in outcomes.itertuples(index=False):
        train = outcomes[outcomes.event_date < row.event_date]
        group = train[(train.event_type == row.event_type) & (train.event_direction == row.event_direction)]
        if len(group) >= min_group_observations:
            rate, n = float((group[col] > 0).mean()), int(len(group))
        elif len(train) >= min_train_events:
            rate, n = float((train[col] > 0).mean()), int(len(train))
        else:
            rate, n = .5, int(len(train))
        actual = float(getattr(row, col))
        rows.append({"event_id": row.event_id, "symbol": row.symbol, "event_date": row.event_date,
                     "event_type": row.event_type, "event_direction": row.event_direction,
                     "prediction_positive_rate": rate, "actual_abnormal_return": actual,
                     "actual_positive": int(actual > 0), "training_sample_size": n})
    return pd.DataFrame(rows)


def evaluate_predictions(predictions: pd.DataFrame) -> dict[str, float | int | None]:
    if predictions.empty:
        return {"n": 0, "accuracy_at_0_5": None, "brier_score": None, "mean_abnormal_return": None, "positive_rate": None}
    y, p = predictions.actual_positive.astype(float), predictions.prediction_positive_rate.astype(float)
    return {"n": int(len(predictions)), "accuracy_at_0_5": float(((p >= .5).astype(int) == y).mean()),
            "brier_score": float(((p-y)**2).mean()),
            "mean_abnormal_return": float(predictions.actual_abnormal_return.mean()),
            "positive_rate": float(y.mean())}


def load_csv_inputs(prices_path: str | Path, events_path: str | Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    return pd.read_csv(prices_path), pd.read_csv(events_path)
