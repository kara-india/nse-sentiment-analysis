"""Point-in-time OHLCV technical and intraday context features."""
from __future__ import annotations
import pandas as pd
REQUIRED={"open","high","low","close","volume"}

def _bars(bars:pd.DataFrame)->pd.DataFrame:
 missing=REQUIRED-set(bars.columns)
 if missing: raise ValueError(f"Missing OHLCV columns: {sorted(missing)}")
 d=bars.copy()
 for c in REQUIRED: d[c]=pd.to_numeric(d[c],errors="coerce")
 d=d.dropna(subset=list(REQUIRED)).sort_index()
 if (d[["open","high","low","close"]]<=0).any().any(): raise ValueError("OHLC prices must be positive")
 if (d.volume<0).any(): raise ValueError("Volume cannot be negative")
 return d

def calculate_atr(bars:pd.DataFrame,period:int=14)->pd.Series:
 d=_bars(bars);prev=d.close.shift()
 tr=pd.concat([d.high-d.low,(d.high-prev).abs(),(d.low-prev).abs()],axis=1).max(axis=1)
 return tr.ewm(alpha=1/period,adjust=False,min_periods=period).mean()

def calculate_rsi(close:pd.Series,period:int=14)->pd.Series:
 delta=pd.to_numeric(close,errors="coerce").diff();up=delta.clip(lower=0);down=-delta.clip(upper=0)
 au=up.ewm(alpha=1/period,adjust=False,min_periods=period).mean();ad=down.ewm(alpha=1/period,adjust=False,min_periods=period).mean()
 rs=au/ad.replace(0,float("nan"));out=100-100/(1+rs)
 out=out.mask((ad==0)&(au>0),100);return out.mask((ad==0)&(au==0),50)

def calculate_adx(bars:pd.DataFrame,period:int=14)->pd.Series:
 d=_bars(bars);up=d.high.diff();down=-d.low.diff()
 pdm=up.where((up>down)&(up>0),0.0);mdm=down.where((down>up)&(down>0),0.0);prev=d.close.shift()
 tr=pd.concat([d.high-d.low,(d.high-prev).abs(),(d.low-prev).abs()],axis=1).max(axis=1)
 atr=tr.ewm(alpha=1/period,adjust=False,min_periods=period).mean()
 pdi=100*pdm.ewm(alpha=1/period,adjust=False,min_periods=period).mean()/atr.replace(0,float("nan"))
 mdi=100*mdm.ewm(alpha=1/period,adjust=False,min_periods=period).mean()/atr.replace(0,float("nan"))
 dx=100*(pdi-mdi).abs()/(pdi+mdi).replace(0,float("nan"))
 return dx.ewm(alpha=1/period,adjust=False,min_periods=period).mean()

def technical_snapshot(bars:pd.DataFrame,*,volume_window:int=20)->dict[str,float|None]:
 d=_bars(bars)
 if len(d)<2:return {}
 c=d.close;r=c.pct_change();atr=calculate_atr(d);rsi=calculate_rsi(c);adx=calculate_adx(d)
 def latest(series):return float(series.iloc[-1]) if len(series) and pd.notna(series.iloc[-1]) else None
 prior_vol=d.volume.tail(volume_window).iloc[:-1].mean() if len(d)>1 else 0
 last=d.iloc[-1]
 return {"return_1d_pct":float((c.iloc[-1]/c.iloc[-2]-1)*100),
 "return_5d_pct":float((c.iloc[-1]/c.iloc[-6]-1)*100) if len(d)>=6 else None,
 "return_20d_pct":float((c.iloc[-1]/c.iloc[-21]-1)*100) if len(d)>=21 else None,
 "realized_vol_20d_pct":float(r.tail(20).std(ddof=1)*(252**.5)*100) if r.count()>=5 else None,
 "rsi_14":latest(rsi),"atr_14":latest(atr),"atr_pct":latest(atr)/float(last.close)*100 if latest(atr) is not None else None,
 "adx_14":latest(adx),"close_vs_sma20_pct":float((c.iloc[-1]/c.rolling(20).mean().iloc[-1]-1)*100) if len(d)>=20 else None,
 "close_vs_sma50_pct":float((c.iloc[-1]/c.rolling(50).mean().iloc[-1]-1)*100) if len(d)>=50 else None,
 "volume_ratio_20d":float(last.volume/prior_vol) if pd.notna(prior_vol) and prior_vol>0 else None,
 "range_pct":float((last.high-last.low)/last.close*100),
 "close_location_in_range":float((last.close-last.low)/(last.high-last.low)) if last.high>last.low else .5,
 "distance_from_20d_high_pct":float((last.close/d.high.tail(20).max()-1)*100),
 "distance_from_20d_low_pct":float((last.close/d.low.tail(20).min()-1)*100)}

def opening_range_features(intraday:pd.DataFrame,*,range_end:str="09:30")->dict[str,float|None]:
 d=_bars(intraday)
 if not isinstance(d.index,pd.DatetimeIndex):raise ValueError("Intraday bars require DatetimeIndex")
 day=d.index[-1].date();session=d[d.index.date==day]
 if session.empty:return {}
 boundary=pd.Timestamp(f"{day} {range_end}")
 if session.index.tz is not None:boundary=boundary.tz_localize(session.index.tz)
 opening=session[session.index<=boundary]
 if opening.empty:return {}
 high=float(opening.high.max());low=float(opening.low.min());last=float(session.close.iloc[-1])
 return {"opening_range_high":high,"opening_range_low":low,"opening_range_width_pct":(high-low)/low*100 if low else None,
 "last_vs_or_high_pct":(last/high-1)*100 if high else None,"last_vs_or_low_pct":(last/low-1)*100 if low else None,
 "breakout_above_or":float(last>high),"breakdown_below_or":float(last<low)}
