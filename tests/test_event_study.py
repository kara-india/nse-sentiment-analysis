import pandas as pd
import pytest
from event_features import EventFacts, build_numeric_features
from event_study import build_event_outcomes, summarize_event_priors, attach_historical_priors
from scoring import score_catalyst
from backtest import walk_forward_evaluate, evaluate_predictions

def prices():
 d=pd.date_range('2025-01-01',periods=8,freq='B')
 return pd.DataFrame({'date':list(d)*2,'symbol':['AAA']*8+['BBB']*8,'close':[100,101,103,104,103,106,105,108]+[50,49,48,48.5,49,47,46,45],'benchmark_close':[100,100.5,101,101.5,102,102.5,103,104]*2})
def events():
 d=pd.date_range('2025-01-02',periods=5,freq='B')
 return pd.DataFrame({'event_id':[f'e{i}' for i in range(5)],'symbol':['AAA','BBB','AAA','BBB','AAA'],'event_date':d,'event_type':['ORDER_WIN','ORDER_WIN','EARNINGS','ORDER_WIN','ORDER_WIN'],'event_direction':['POSITIVE','POSITIVE','POSITIVE','NEGATIVE','POSITIVE']})

def test_event_facts_scale_features():
 f=EventFacts(event_type='ORDER_WIN',event_direction='POSITIVE',amount_inr_cr=50,confidence=.9,announcement_novelty='NEW')
 x=build_numeric_features(f,market_cap_cr=300,annual_revenue_cr=200)
 assert x['amount_to_market_cap']==pytest.approx(50/300); assert x['amount_to_annual_revenue']==.25

def test_event_facts_reject_unknown_type():
 with pytest.raises(ValueError): EventFacts(event_type='GOOD_NEWS',event_direction='POSITIVE',confidence=.5)

def test_event_outcomes_market_adjusted():
 o=build_event_outcomes(prices(),events()); r=o[o.event_id=='e0'].iloc[0]
 assert r.abnormal_return_1d==pytest.approx((101/100-1)-(100.5/100-1)); assert pd.notna(r.abnormal_return_3d)

def test_event_at_first_price_date_omitted():
 e=pd.DataFrame([{'event_id':'first','symbol':'AAA','event_date':'2025-01-01','event_type':'DIVIDEND','event_direction':'POSITIVE'}])
 assert build_event_outcomes(prices(),e).empty

def test_event_study_requires_columns():
 with pytest.raises(ValueError): build_event_outcomes(pd.DataFrame(),pd.DataFrame())

def test_priors_include_n_and_win_rate():
 o=pd.DataFrame({'event_type':['DIVIDEND']*4,'event_direction':['POSITIVE']*4,'abnormal_return_1d':[.01,-.01,.02,.03]})
 p=summarize_event_priors(o,min_observations=3); assert p.iloc[0].n==4 and p.iloc[0].positive_rate==.75 and p.iloc[0].prior_reliability=='USABLE_SAMPLE'

def test_unseen_prior_is_missing():
 c=pd.DataFrame({'event_type':['ORDER_WIN'],'event_direction':['POSITIVE']}); p=pd.DataFrame(columns=['event_type','event_direction','n','positive_rate','mean_abnormal_return','prior_reliability'])
 assert pd.isna(attach_historical_priors(c,p).iloc[0].historical_positive_rate)

def test_missing_history_not_bullish():
 s=score_catalyst(facts={'event_direction':'UNCLEAR'},historical_positive_rate=None,historical_mean_abnormal_return=None)
 assert s.historical_sample_size==0 and s.historical_positive_rate is None and any('unavailable' in x for x in s.explanation)

def test_gap_risk_penalty_reduces_score():
 kw=dict(facts={'event_direction':'POSITIVE','announcement_novelty':'NEW'},historical_positive_rate=.8,historical_mean_abnormal_return=.02,historical_sample_size=50,sentiment_score=.7,materiality='HIGH')
 assert score_catalyst(**kw).score>score_catalyst(**kw,gap_pct=7).score

def test_walk_forward_never_trains_on_same_day():
 p=walk_forward_evaluate(prices(),events(),min_train_events=1); first=p.event_date.min()
 assert (p[p.event_date==first].training_sample_size==0).all()

def test_backtest_metrics_bounded():
 m=evaluate_predictions(walk_forward_evaluate(prices(),events(),min_train_events=1)); assert m['n']>0 and 0<=m['brier_score']<=1

def test_no_matching_symbol_has_empty_prediction():
 e=pd.DataFrame([{'event_id':'x','symbol':'NONE','event_date':'2025-01-02','event_type':'EARNINGS','event_direction':'POSITIVE'}])
 assert walk_forward_evaluate(prices(),e).empty
