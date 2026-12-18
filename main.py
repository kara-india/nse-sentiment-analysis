"""CLI for exchange collection, event studies and walk-forward backtest."""
from __future__ import annotations
import argparse, logging
from datetime import date, datetime
from pathlib import Path
import pandas as pd
from collector import AnnouncementCollector
from config import IST, live_window, overnight_window
from database import Database
from backtest import load_csv_inputs, walk_forward_evaluate, evaluate_predictions
from event_study import build_event_outcomes, summarize_event_priors

def build_parser() -> argparse.ArgumentParser:
    p=argparse.ArgumentParser(description="NSE/BSE filing sentiment and event-study engine")
    p.add_argument("--mode",choices=("overnight","live","preopen","backtest","event-study"),default="overnight")
    p.add_argument("--date",type=date.fromisoformat); p.add_argument("--lookback-hours",type=float,default=2.0)
    p.add_argument("--db",default="filings.db"); p.add_argument("--exchange",choices=("both","BSE","NSE"),default="both")
    p.add_argument("--prices"); p.add_argument("--events"); p.add_argument("--horizon",type=int,choices=(1,3,5),default=1)
    p.add_argument("--out-dir",default="reports"); p.add_argument("--log-level",default="INFO")
    return p

def main() -> int:
    a=build_parser().parse_args()
    logging.basicConfig(level=getattr(logging,a.log_level.upper(),logging.INFO),format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    out=Path(a.out_dir); out.mkdir(parents=True,exist_ok=True)
    if a.mode in ("backtest","event-study"):
        if not a.prices or not a.events: raise SystemExit(f"--mode {a.mode} requires --prices and --events CSV paths")
        prices,events=load_csv_inputs(a.prices,a.events)
        if a.mode=="event-study":
            outcomes=build_event_outcomes(prices,events); priors=summarize_event_priors(outcomes,horizon=a.horizon)
            outcomes.to_csv(out/"event_outcomes.csv",index=False); priors.to_csv(out/f"event_priors_{a.horizon}d.csv",index=False)
            print(f"Computed {len(outcomes)} event outcomes and {len(priors)} event subtype priors")
        else:
            preds=walk_forward_evaluate(prices,events,horizon=a.horizon); preds.to_csv(out/f"walk_forward_predictions_{a.horizon}d.csv",index=False)
            print(f"Walk-forward metrics: {evaluate_predictions(preds)}")
        return 0
    now=datetime.now(IST)
    if a.mode=="overnight": start,end=overnight_window(a.date or now.date())
    elif a.mode=="live":
        from datetime import timedelta
        start,end=live_window(now,timedelta(hours=a.lookback_hours))
    else: raise SystemExit("preopen mode requires authenticated broker/exchange market-data adapter; not enabled")
    exchanges=("BSE","NSE") if a.exchange=="both" else (a.exchange,)
    with Database(a.db) as db, AnnouncementCollector() as collector:
        fresh,inserted,skipped=collector.collect_and_store(db,start,end,exchanges)
    print(f"Window: {start.isoformat()} to {end.isoformat()}")
    print(f"Collected {len(fresh)} new filing(s); inserted={inserted}; skipped={skipped}; db={a.db}")
    return 0

if __name__=="__main__": raise SystemExit(main())
