"""Unit tests for the deterministic risk scoring service."""

from app.domain.risk_catalog import RiskBand, RiskCategory, RiskSeverity
from app.schemas.risk import Risk
from app.services.risk_scoring_service import assess_risk


def _risk(category: RiskCategory, severity: RiskSeverity) -> Risk:
    return Risk(clause_id="C1", category=category, severity=severity, description="x")


def test_no_risks_is_low_band_and_zero_score() -> None:
    assessment = assess_risk([])
    assert assessment.score == 0.0
    assert assessment.band == RiskBand.LOW
    assert assessment.total_risks == 0
    assert assessment.breakdown == []


def test_single_critical_liability_is_critical() -> None:
    assessment = assess_risk([_risk(RiskCategory.LIABILITY, RiskSeverity.CRITICAL)])
    assert assessment.score == 100.0
    assert assessment.band == RiskBand.CRITICAL


def test_score_is_bounded_and_monotonic_with_volume() -> None:
    one = assess_risk([_risk(RiskCategory.PAYMENT_TERMS, RiskSeverity.MEDIUM)])
    many = assess_risk(
        [_risk(RiskCategory.PAYMENT_TERMS, RiskSeverity.MEDIUM) for _ in range(5)]
    )
    assert 0.0 <= one.score <= 100.0
    assert 0.0 <= many.score <= 100.0
    assert many.score > one.score


def test_breakdown_sorted_desc_and_grouped() -> None:
    assessment = assess_risk(
        [
            _risk(RiskCategory.LIABILITY, RiskSeverity.CRITICAL),
            _risk(RiskCategory.GOVERNING_LAW, RiskSeverity.LOW),
            _risk(RiskCategory.GOVERNING_LAW, RiskSeverity.LOW),
        ]
    )
    assert assessment.total_risks == 3
    assert len(assessment.breakdown) == 2
    scores = [item.score for item in assessment.breakdown]
    assert scores == sorted(scores, reverse=True)


def test_low_severity_low_weight_stays_low_band() -> None:
    assessment = assess_risk([_risk(RiskCategory.GOVERNING_LAW, RiskSeverity.LOW)])
    assert assessment.band == RiskBand.LOW
