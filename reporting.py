"""Markdown and CSV research shortlist output."""
from __future__ import annotations
from pathlib import Path
import pandas as pd


def export_watchlist(candidates: pd.DataFrame, out_dir: str | Path, trading_date: str) -> tuple[Path, Path]:
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    csv_path = out / f"daily_watchlist_{trading_date}.csv"
    md_path = out / f"daily_watchlist_{trading_date}.md"
    frame = candidates.copy()
    sort_cols = [c for c in ("catalyst_score", "materiality_rating") if c in frame]
    if sort_cols: frame = frame.sort_values(sort_cols, ascending=[False] * len(sort_cols))
    frame.to_csv(csv_path, index=False)
    lines = [f"# Intraday catalyst watchlist — {trading_date}", "", "> Research shortlist only. Confirm live liquidity, price discovery, market regime and filing details before any decision.", ""]
    if frame.empty: lines.append("No candidates met configured research filters.")
    else:
        for row in frame.to_dict(orient="records"):
            lines.extend([f"## {row.get('symbol', 'UNKNOWN')} — {row.get('event_type', 'EVENT')}",
                          f"- Catalyst score: {row.get('catalyst_score', 'n/a')} | Confidence: {row.get('confidence', 'n/a')}",
                          f"- Historical positive rate: {row.get('historical_positive_rate', 'unknown')} (n={row.get('historical_n', 0)})",
                          f"- Historical mean abnormal return: {row.get('historical_mean_abnormal_return', 'unknown')}",
                          f"- Rationale: {row.get('rationale', 'Review the source filing.')}", ""])
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return csv_path, md_path
