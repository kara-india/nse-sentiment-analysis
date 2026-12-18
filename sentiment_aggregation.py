"""Source-aware financial news sentiment aggregation and context alerts."""
from __future__ import annotations
from typing import Any,Iterable
import pandas as pd

DEFAULT_SOURCE_CREDIBILITY={"exchange_filing":1.0,"regulator":1.0,"issuer_release":.9,"reputable_financial_media":.82,"broker_research":.72,"general_media":.65,"social":.35,"unknown":.5}

def credibility_weight(source_type:str,weights:dict[str,float]|None=None)->float:
 table=weights or DEFAULT_SOURCE_CREDIBILITY
 return float(table.get(source_type,table["unknown"]))

def deduplicate_company_articles(records:Iterable[dict[str,Any]])->list[dict[str,Any]]:
 """Choose the highest confidence/importance copy per article and company."""
 selected={}
 for row in records:
  key=(str(row["article_id"]),str(row["company"]).strip().casefold())
  prior=selected.get(key);rank=(float(row.get("confidence",0)),float(row.get("importance",0)))
  if prior is None or rank>(float(prior.get("confidence",0)),float(prior.get("importance",0))):selected[key]=dict(row)
 return list(selected.values())

def calibrated_article_score(raw_score:float,importance:float,confidence:float,source_type:str,*,anchors:dict[str,float]|None=None,source_weights:dict[str,float]|None=None)->float:
 """Calibrate an LLM score to reviewed anchors; without anchors shrink toward zero."""
 raw=max(-1,min(1,float(raw_score)));conf=max(0,min(1,float(confidence)));imp=max(0,min(1,float(importance)))
 if anchors:
  values=[max(-1,min(1,float(v))) for v in anchors.values()]
  center=sum(values)/len(values);spread=max(.25,(max(values)-min(values))/2)
  adjusted=max(-1,min(1,(raw-center)/spread))
 else:adjusted=raw*.65
 return max(-1,min(1,adjusted*conf*imp*credibility_weight(source_type,source_weights)))

def propagate_sector_sentiment(records:Iterable[dict[str,Any]],sector_members:dict[str,list[dict[str,Any]]],*,propagation_cap:float=.3,confidence_cap:float=.45)->list[dict[str,Any]]:
 """Add explicitly indirect sector rows with lower confidence than direct news."""
 output=[]
 for row in records:
  output.append(dict(row))
  if row.get("news_type") not in {"sector_wide","macro"}:continue
  for sector in row.get("sectors") or []:
   members=sector_members.get(sector,[]);total=sum(max(0,float(x.get("index_weight",0))) for x in members)
   if total<=0:continue
   for co in members:
    weight=max(0,float(co.get("index_weight",0)))/total
    score=max(-1,min(1,float(row.get("sentiment_score",0))*propagation_cap*weight*len(members)))
    if abs(score)<.015:continue
    output.append({"article_id":row["article_id"],"company":co["name"],"sector":sector,"sentiment_score":score,
      "confidence":min(confidence_cap,float(row.get("confidence",0))*weight),"importance":float(row.get("importance",0)),
      "source_type":row.get("source_type","unknown"),"published_at":row["published_at"],"direct_mention":False,
      "propagated":True,"parent_article_id":row["article_id"],"provenance":"sector_propagation"})
 return output

def rolling_sentiment_signals(records:pd.DataFrame,*,recent_hours:int=6,baseline_hours:int=18,spike_threshold:float=.5,reversal_threshold:float=.35,as_of:Any=None)->pd.DataFrame:
 required={"company","published_at","sentiment_score","confidence","importance","sector"};missing=required-set(records.columns)
 if missing:raise ValueError(f"Missing columns: {sorted(missing)}")
 d=records.copy();d["published_at"]=pd.to_datetime(d.published_at,utc=True)
 now=pd.Timestamp(as_of) if as_of is not None else d.published_at.max()
 if now.tzinfo is None:now=now.tz_localize("UTC")
 now=now.tz_convert("UTC");w=d.confidence.clip(0,1)*d.importance.clip(0,1)
 d["_weighted"]=d.sentiment_score.clip(-1,1)*w;d["_weight"]=w;rows=[]
 for company,g in d.groupby("company"):
  recent=g[(g.published_at>now-pd.Timedelta(hours=recent_hours))&(g.published_at<=now)]
  base=g[(g.published_at>now-pd.Timedelta(hours=recent_hours+baseline_hours))&(g.published_at<=now-pd.Timedelta(hours=recent_hours))]
  def mean(x):return float(x._weighted.sum()/x._weight.sum()) if not x.empty and x._weight.sum()>0 else None
  r,b=mean(recent),mean(base);delta=r-b if r is not None and b is not None else None
  sector=g.sector.dropna().iloc[-1] if g.sector.notna().any() else None
  rows.append({"company":company,"sector":sector,"recent_score":r,"baseline_score":b,"delta":delta,"recent_articles":len(recent),
   "company_spike":bool(r is not None and abs(r)>=spike_threshold),"sentiment_reversal":bool(delta is not None and abs(delta)>=reversal_threshold)})
 return pd.DataFrame(rows)
