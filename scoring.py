"""Explainable catalyst ranking from extraction facts and historical evidence."""
from __future__ import annotations
from dataclasses import dataclass
import math
from typing import Any

@dataclass(frozen=True)
class CatalystScore:
    score: float
    confidence: float
    historical_positive_rate: float | None
    historical_mean_abnormal_return: float | None
    historical_sample_size: int
    components: dict[str, float | None]
    explanation: list[str]


def score_catalyst(*, facts: dict[str, Any], historical_positive_rate: float | None,
                   historical_mean_abnormal_return: float | None, historical_sample_size: int = 0,
                   sentiment_score: float = 0.0, materiality: str = "LOW",
                   relative_amount: float | None = None, surprise_pct: float | None = None,
                   gap_pct: float | None = None, relative_volume: float | None = None) -> CatalystScore:
    """Ranking heuristic, not a calibrated probability. Missing history is unknown."""
    direction = {"POSITIVE": 1.0, "NEGATIVE": -1.0, "MIXED": 0.0, "UNCLEAR": 0.0}.get(facts.get("event_direction", "UNCLEAR"), 0.0)
    mat = {"HIGH": 1.0, "MEDIUM": .65, "LOW": .25}.get(materiality, .25)
    novelty = {"NEW": 1.0, "UPDATE": .7, "RUMOUR_CONFIRMATION": .6, "ROUTINE": .15, "UNCLEAR": .4}.get(facts.get("announcement_novelty", "UNCLEAR"), .4)
    c: dict[str, float | None] = {
        "filing_direction": direction * .12,
        "llm_sentiment": max(-1, min(1, sentiment_score)) * .10,
        "materiality": (mat - .5) * .08,
        "novelty": (novelty - .5) * .06,
        "relative_amount": math.tanh(max(0, relative_amount) * 5) * direction * .10 if relative_amount is not None else None,
        "surprise": math.tanh(surprise_pct / 20) * .14 if surprise_pct is not None else None,
    }
    prior_conf = min(1, historical_sample_size / 50) if historical_sample_size > 0 else 0
    if historical_positive_rate is not None and historical_sample_size > 0:
        shrunk_rate = .5 + (historical_positive_rate - .5) * prior_conf
        c["historical_win_rate"] = (shrunk_rate - .5) * .60
    else:
        c["historical_win_rate"] = None
    c["historical_mean_abnormal_return"] = (math.tanh(historical_mean_abnormal_return / .02) * .25 * prior_conf
        if historical_mean_abnormal_return is not None and historical_sample_size >= 5 else None)
    c["gap_context"] = (max(-.12, min(.06, direction * gap_pct / 50)) - (.10 if abs(gap_pct) > 5 else 0)
        if gap_pct is not None else None)
    c["relative_volume"] = max(-.04, min(.04, math.log(max(relative_volume, .1)) * .02)) if relative_volume is not None else None
    vals = [v for v in c.values() if v is not None]
    score = max(-1, min(1, sum(vals)))
    coverage = len(vals) / len(c)
    confidence = min(.95, .20 + .55 * coverage + .20 * prior_conf)
    explanation = []
    explanation.append(f"Historical comparable events: n={historical_sample_size}; positive abnormal-return rate={historical_positive_rate!r}." if historical_sample_size else "No sufficiently comparable historical event sample; historical prior is unavailable.")
    if surprise_pct is None: explanation.append("No consensus surprise supplied; earnings/news surprise component is unknown.")
    if relative_amount is None: explanation.append("No company-scale denominator supplied; transaction-size component is unknown.")
    if gap_pct is not None and abs(gap_pct) > 5: explanation.append("Pre-open gap exceeds 5%; exhaustion/chase risk penalty applied.")
    explanation.append("Score is a heuristic ranking signal, not a calibrated probability or trade instruction.")
    return CatalystScore(score, confidence, historical_positive_rate, historical_mean_abnormal_return,
                         historical_sample_size, c, explanation)
