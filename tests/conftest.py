"""Shared test fixtures, including a fully mocked LLM (no real API calls)."""

from typing import Any

import pytest
from langchain_core.runnables import Runnable, RunnableLambda

from app.core.config import Settings
from app.domain.risk_catalog import RiskCategory, RiskSeverity
from app.schemas.analysis import ExecutiveSummary
from app.schemas.clause import ClauseDraft, ClauseList
from app.schemas.contradiction import Contradiction, ContradictionList
from app.schemas.obligation import Obligation, ObligationList
from app.schemas.risk import Risk, RiskList


class FakeChatModel:
    """Minimal stand-in for a chat model that returns canned structured output.

    ``with_structured_output`` returns a Runnable mapped to the requested schema,
    so chains built as ``prompt | model.with_structured_output(Schema)`` work.
    """

    def __init__(self, responses: dict[type, Any]) -> None:
        self._responses = responses

    def with_structured_output(self, schema: type, **_: Any) -> Runnable:
        response = self._responses[schema]
        return RunnableLambda(lambda _input, _r=response: _r)


@pytest.fixture
def fake_responses() -> dict[type, Any]:
    return {
        ClauseList: ClauseList(
            clauses=[
                ClauseDraft(title="Pago", text="El cliente pagará en 30 días."),
                ClauseDraft(title="Terminación", text="Cualquiera puede terminar."),
            ]
        ),
        RiskList: RiskList(
            risks=[
                Risk(
                    clause_id="C1",
                    category=RiskCategory.PAYMENT_TERMS,
                    severity=RiskSeverity.HIGH,
                    description="Plazo de pago amplio.",
                    recommendation="Reducir a 15 días.",
                ),
                Risk(
                    clause_id="C99",  # invalid id -> must be filtered out
                    category=RiskCategory.OTHER,
                    severity=RiskSeverity.LOW,
                    description="Riesgo huérfano.",
                ),
            ]
        ),
        ObligationList: ObligationList(
            obligations=[
                Obligation(
                    clause_id="C1",
                    obligated_party="Cliente",
                    action="Pagar",
                    deadline="30 días",
                )
            ]
        ),
        ContradictionList: ContradictionList(
            contradictions=[
                Contradiction(
                    clause_ids=["C1", "C2"],
                    explanation="Conflicto de plazos.",
                    severity=RiskSeverity.MEDIUM,
                )
            ]
        ),
        ExecutiveSummary: ExecutiveSummary(
            summary="Riesgo moderado.", key_points=["Plazo de pago alto"]
        ),
    }


@pytest.fixture
def fake_model(fake_responses: dict[type, Any]) -> FakeChatModel:
    return FakeChatModel(fake_responses)


@pytest.fixture
def test_settings() -> Settings:
    return Settings(llm_provider="openai", openai_api_key="test-key")
