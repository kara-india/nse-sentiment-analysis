from analyzer import AnalysisResult, LLMFilingAnalysis, build_analysis_prompt
import pytest

def test_analysis_result_contract():
 x=AnalysisResult(sentiment='BULLISH',sentiment_score=.7,catalyst_type='Order Win',deal_value_cr=50,materiality_rating='HIGH',two_line_summary='The company received a firm order. The order is meaningful relative to revenue.',intraday_trade_bias='LONG_WATCH')
 assert x.sentiment_score==.7

def test_analysis_result_rejects_extra_fields():
 with pytest.raises(ValueError): AnalysisResult(sentiment='BULLISH',sentiment_score=.7,catalyst_type='Order Win',materiality_rating='HIGH',two_line_summary='This summary is long enough to pass.',intraday_trade_bias='LONG_WATCH',guaranteed_return=10)

def test_prompt_contains_event_schema():
 p=build_analysis_prompt(headline='Order win',pdf_text='Firm order received')
 assert 'event_facts' in p

def test_llm_schema_contains_two_objects():
 s=LLMFilingAnalysis.model_json_schema()['properties']; assert 'analysis' in s and 'event_facts' in s
