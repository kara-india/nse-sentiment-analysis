"""Event taxonomy, structured fact extraction and leakage-safe features."""
from __future__ import annotations
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

EventType = Literal["EARNINGS", "DIVIDEND", "ACQUISITION", "DIVESTITURE", "MERGER_DEMERGER", "ORDER_WIN", "ORDER_LOSS", "CAPACITY_EXPANSION", "REGULATORY_APPROVAL", "REGULATORY_PENALTY", "CREDIT_RATING", "PROMOTER_PLEDGE", "FUNDRAISE_DEBT", "FUNDRAISE_EQUITY", "BUYBACK", "OTHER_MATERIAL"]

class EventFacts(BaseModel):
    """Facts extracted from filing; unsupported quantities remain null."""
    model_config = ConfigDict(extra="forbid")
    event_type: EventType
    event_direction: Literal["POSITIVE", "NEGATIVE", "MIXED", "UNCLEAR"]
    announcement_novelty: Literal["NEW", "UPDATE", "RUMOUR_CONFIRMATION", "ROUTINE", "UNCLEAR"] = "UNCLEAR"
    transaction_role: Literal["ACQUIRER", "TARGET", "SELLER", "ISSUER", "COUNTERPARTY", "NOT_APPLICABLE", "UNCLEAR"] = "UNCLEAR"
    amount_inr_cr: float | None = Field(default=None, ge=0)
    amount_type: str | None = Field(default=None, max_length=80)
    revenue_inr_cr: float | None = Field(default=None, ge=0)
    ebitda_inr_cr: float | None = Field(default=None, ge=0)
    order_duration_months: float | None = Field(default=None, ge=0)
    dividend_per_share_inr: float | None = Field(default=None, ge=0)
    dividend_yield_pct: float | None = Field(default=None, ge=0, le=100)
    dividend_change_pct: float | None = None
    eps_reported: float | None = None
    eps_estimate: float | None = None
    revenue_reported_inr_cr: float | None = Field(default=None, ge=0)
    revenue_estimate_inr_cr: float | None = Field(default=None, ge=0)
    guidance_direction: Literal["RAISED", "REITERATED", "LOWERED", "WITHDRAWN", "NOT_GIVEN"] = "NOT_GIVEN"
    regulatory_severity: Literal["APPROVAL", "OBSERVATION", "WARNING", "RESTRICTION", "PENALTY", "BAN", "NOT_APPLICABLE", "UNCLEAR"] = "NOT_APPLICABLE"
    pledge_change_pct_points: float | None = None
    completion_conditions: list[str] = Field(default_factory=list)
    risks_and_caveats: list[str] = Field(default_factory=list)
    evidence_quotes: list[str] = Field(default_factory=list, max_length=8)
    confidence: float = Field(ge=0, le=1)

    @field_validator("evidence_quotes")
    @classmethod
    def quotes_short(cls, values: list[str]) -> list[str]:
        return [v.strip()[:300] for v in values if v.strip()]


def _safe_ratio(numerator: float | None, denominator: float | None) -> float | None:
    if numerator is None or denominator in (None, 0):
        return None
    return float(numerator) / float(denominator)


def build_numeric_features(facts: EventFacts, *, market_cap_cr: float | None = None,
                           annual_revenue_cr: float | None = None,
                           avg_daily_turnover_cr: float | None = None) -> dict[str, float | str | None]:
    """Create scale-aware features using only announcement-time data."""
    eps_surprise = None
    if facts.eps_reported is not None and facts.eps_estimate not in (None, 0):
        eps_surprise = (facts.eps_reported - facts.eps_estimate) / abs(facts.eps_estimate) * 100
    rev_surprise = None
    if facts.revenue_reported_inr_cr is not None and facts.revenue_estimate_inr_cr not in (None, 0):
        rev_surprise = (facts.revenue_reported_inr_cr - facts.revenue_estimate_inr_cr) / abs(facts.revenue_estimate_inr_cr) * 100
    return {
        "event_type": facts.event_type, "event_direction": facts.event_direction,
        "announcement_novelty": facts.announcement_novelty, "transaction_role": facts.transaction_role,
        "amount_to_market_cap": _safe_ratio(facts.amount_inr_cr, market_cap_cr),
        "amount_to_annual_revenue": _safe_ratio(facts.amount_inr_cr, annual_revenue_cr),
        "amount_to_avg_daily_turnover": _safe_ratio(facts.amount_inr_cr, avg_daily_turnover_cr),
        "order_duration_months": facts.order_duration_months,
        "dividend_yield_pct": facts.dividend_yield_pct, "dividend_change_pct": facts.dividend_change_pct,
        "eps_surprise_pct": eps_surprise, "revenue_surprise_pct": rev_surprise,
        "guidance_direction": facts.guidance_direction, "regulatory_severity": facts.regulatory_severity,
        "pledge_change_pct_points": facts.pledge_change_pct_points,
        "extraction_confidence": facts.confidence,
    }
