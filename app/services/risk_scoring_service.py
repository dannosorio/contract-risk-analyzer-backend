"""Deterministic risk scoring.

The LLM classifies risks (category + severity); the overall risk level is computed
here with a transparent, auditable formula and never by the model.
"""

from collections import defaultdict
from collections.abc import Sequence

from app.domain.risk_catalog import (
    RISK_CATALOG,
    RiskBand,
    RiskCategory,
    category_weight,
    severity_weight,
)
from app.schemas.analysis import CategoryRiskBreakdown, RiskAssessment
from app.schemas.risk import Risk

# Score thresholds (0-100) -> aggregated band.
_BAND_THRESHOLDS: tuple[tuple[float, RiskBand], ...] = (
    (25.0, RiskBand.LOW),
    (50.0, RiskBand.MEDIUM),
    (75.0, RiskBand.HIGH),
)


def _risk_weight(risk: Risk) -> float:
    """Normalized contribution of a single risk in [0, 1]."""
    return severity_weight(risk.severity) * category_weight(risk.category)


def _aggregate(weights: Sequence[float]) -> float:
    """Probabilistic-OR aggregation into a 0-100 score.

    Dominated by the most severe risks while still increasing with volume, and
    always bounded to [0, 100].
    """
    product = 1.0
    for weight in weights:
        product *= 1.0 - weight
    return round((1.0 - product) * 100.0, 1)


def _band_for(score: float) -> RiskBand:
    for threshold, band in _BAND_THRESHOLDS:
        if score < threshold:
            return band
    return RiskBand.CRITICAL


def assess_risk(risks: Sequence[Risk]) -> RiskAssessment:
    """Compute the deterministic aggregated risk assessment."""
    overall_score = _aggregate([_risk_weight(risk) for risk in risks])

    grouped: dict[RiskCategory, list[float]] = defaultdict(list)
    for risk in risks:
        grouped[risk.category].append(_risk_weight(risk))

    breakdown = [
        CategoryRiskBreakdown(
            category=category,
            label=RISK_CATALOG[category].label_es,
            risk_count=len(weights),
            score=_aggregate(weights),
        )
        for category, weights in grouped.items()
    ]
    breakdown.sort(key=lambda item: item.score, reverse=True)

    return RiskAssessment(
        score=overall_score,
        band=_band_for(overall_score),
        total_risks=len(risks),
        breakdown=breakdown,
    )
