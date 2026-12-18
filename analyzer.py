"""Validated LLM extraction for event facts; empirical returns are separate."""
from __future__ import annotations
import json, os
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator
from event_features import EventFacts

class AnalysisResult(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sentiment: Literal["BULLISH", "BEARISH", "NEUTRAL"]
    sentiment_score: float = Field(ge=-1, le=1)
    catalyst_type: str = Field(min_length=1, max_length=80)
    deal_value_cr: float | None = Field(default=None, ge=0)
    materiality_rating: Literal["HIGH", "MEDIUM", "LOW"]
    two_line_summary: str = Field(min_length=20, max_length=500)
    intraday_trade_bias: Literal["LONG_WATCH", "SHORT_WATCH", "IGNORE"]
    @field_validator("two_line_summary")
    @classmethod
    def summary_is_concise(cls, value: str) -> str:
        if len([s for s in value.strip().split(".") if s.strip()]) > 2:
            raise ValueError("two_line_summary must contain no more than two sentences")
        return value.strip()

class LLMFilingAnalysis(BaseModel):
    model_config = ConfigDict(extra="forbid")
    analysis: AnalysisResult
    event_facts: EventFacts

SYSTEM_PROMPT = """You are a forensic analyst of Indian listed-company Regulation 30 disclosures. Extract only facts supported by the filing. Do not infer a stock-price reaction from event type alone. Acquisitions, dividends, order wins and capacity expansions are not automatically bullish. Consider transaction role, size relative to market cap/revenue, financing, conditions, regulatory risk, dividend change vs prior, earnings vs supplied consensus and novelty. Unknowns must be null or UNCLEAR. Include short evidence quotes. Never invent consensus, market data or return probabilities. Historical event-study statistics are supplied by a separate module."""

def build_analysis_prompt(*, headline: str, pdf_text: str, company_name: str | None = None,
                          symbol: str | None = None, market_cap_cr: float | None = None,
                          sector: str | None = None, annual_revenue_cr: float | None = None,
                          estimates: dict | None = None) -> str:
    return json.dumps({"headline": headline, "pdf_text_first_pages": pdf_text[:18000],
        "company": company_name, "symbol": symbol, "market_cap_inr_cr": market_cap_cr,
        "annual_revenue_inr_cr": annual_revenue_cr, "sector": sector,
        "consensus_estimates_if_available": estimates or {},
        "output_schema": LLMFilingAnalysis.model_json_schema()}, ensure_ascii=False)

def analyze_filing(*, headline: str, pdf_text: str, company_name: str | None = None,
                   symbol: str | None = None, market_cap_cr: float | None = None,
                   sector: str | None = None, annual_revenue_cr: float | None = None,
                   estimates: dict | None = None, provider: str | None = None,
                   model: str | None = None) -> LLMFilingAnalysis:
    """Run OpenAI or Gemini structured output. Credentials are explicitly required."""
    provider = (provider or os.getenv("LLM_PROVIDER", "openai")).lower()
    prompt = build_analysis_prompt(headline=headline, pdf_text=pdf_text, company_name=company_name,
        symbol=symbol, market_cap_cr=market_cap_cr, sector=sector,
        annual_revenue_cr=annual_revenue_cr, estimates=estimates)
    if provider == "openai":
        from openai import OpenAI
        key = os.getenv("OPENAI_API_KEY") or os.getenv("LLM_API_KEY")
        if not key: raise RuntimeError("OPENAI_API_KEY or LLM_API_KEY is required")
        response = OpenAI(api_key=key).responses.parse(
            model=model or os.getenv("LLM_MODEL", "gpt-4.1-mini"),
            input=[{"role":"system","content":SYSTEM_PROMPT},{"role":"user","content":prompt}],
            text_format=LLMFilingAnalysis)
        if response.output_parsed is None: raise RuntimeError("OpenAI returned no parsed structured output")
        return response.output_parsed
    if provider == "gemini":
        from google import genai
        from google.genai import types
        key = os.getenv("GEMINI_API_KEY") or os.getenv("LLM_API_KEY")
        if not key: raise RuntimeError("GEMINI_API_KEY or LLM_API_KEY is required")
        response = genai.Client(api_key=key).models.generate_content(
            model=model or os.getenv("LLM_MODEL", "gemini-2.5-flash"),
            contents=f"{SYSTEM_PROMPT}\n\n{prompt}",
            config=types.GenerateContentConfig(response_mime_type="application/json",
                response_schema=LLMFilingAnalysis, temperature=0))
        if not response.text: raise RuntimeError("Gemini returned an empty response")
        return LLMFilingAnalysis.model_validate_json(response.text)
    raise ValueError("LLM_PROVIDER must be 'openai' or 'gemini'")
