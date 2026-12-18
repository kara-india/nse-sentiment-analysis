import pandas as pd
import pytest
from technical_features import calculate_atr,calculate_rsi,calculate_adx,technical_snapshot,opening_range_features
from sentiment_aggregation import credibility_weight,calibrated_article_score,deduplicate_company_articles,propagate_sector_sentiment,rolling_sentiment_signals

def bars(n=60):
 idx=pd.date_range('2025-01-01',periods=n,freq='B')
 close=pd.Series([100+i*.5 for i in range(n)],index=idx)
 return pd.DataFrame({'open':close-.2,'high':close+1,'low':close-1,'close':close,'volume':[1000+i*10 for i in range(n)]},index=idx)

def test_atr_rsi_adx_produce_values():
 d=bars();assert calculate_atr(d).iloc[-1]>0;assert calculate_rsi(d.close).iloc[-1]>50;assert 0<=calculate_adx(d).iloc[-1]<=100

def test_technical_snapshot_has_relative_volume():
 x=technical_snapshot(bars());assert x['volume_ratio_20d']>0;assert x['atr_pct']>0;assert 'return_20d_pct' in x

def test_opening_range_features_requires_datetime_index():
 with pytest.raises(ValueError):opening_range_features(bars().reset_index(drop=True))

def test_opening_range_features_returns_range():
 d=bars(5);d.index=pd.date_range('2025-01-02 09:15',periods=5,freq='5min');x=opening_range_features(d,range_end='09:30');assert x['opening_range_high']>=x['opening_range_low']

def test_credibility_higher_for_official_filing():
 assert credibility_weight('exchange_filing')>credibility_weight('social')

def test_no_anchor_calibration_shrinks_score():
 assert abs(calibrated_article_score(.8,1,1,'unknown'))<.8

def test_dedup_keeps_highest_confidence():
 rows=[{'article_id':'a','company':'ABC','confidence':.5},{'article_id':'a','company':'abc','confidence':.9}]
 assert len(deduplicate_company_articles(rows))==1 and deduplicate_company_articles(rows)[0]['confidence']==.9

def test_sector_propagation_is_marked_and_capped():
 row={'article_id':'a','news_type':'sector_wide','sectors':['Banking'],'sentiment_score':.8,'confidence':.9,'importance':.8,'source_type':'regulator','published_at':'2025-01-01T00:00:00Z'}
 out=propagate_sector_sentiment([row],{'Banking':[{'name':'AAA','index_weight':.8},{'name':'BBB','index_weight':.2}]})
 indirect=[x for x in out if x.get('propagated')];assert indirect and all(x['confidence']<=.45 for x in indirect)

def test_rolling_signals_requires_schema():
 with pytest.raises(ValueError):rolling_sentiment_signals(pd.DataFrame())

def test_rolling_signals_computes_spike_and_reversal():
 data=pd.DataFrame([
 {'company':'AAA','sector':'Banking','published_at':'2025-01-01T00:00:00Z','sentiment_score':-.7,'confidence':1,'importance':1},
 {'company':'AAA','sector':'Banking','published_at':'2025-01-01T10:00:00Z','sentiment_score':.9,'confidence':1,'importance':1},
 ])
 x=rolling_sentiment_signals(data,as_of='2025-01-01T12:00:00Z');assert bool(x.iloc[0].company_spike)
