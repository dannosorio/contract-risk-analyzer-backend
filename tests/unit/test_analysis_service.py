"""Unit tests for the analysis orchestration service (LLM fully mocked)."""

from typing import Any

import pytest

from app.core.config import Settings
from app.services.analysis_service import ContractAnalysisService


@pytest.mark.asyncio
async def test_analyze_assembles_full_response(
    fake_model: Any, test_settings: Settings
) -> None:
    service = ContractAnalysisService(model=fake_model, settings=test_settings)
    result = await service.analyze("Texto del contrato.", language="es")

    assert len(result.clauses) == 2
    assert result.clauses[0].id == "C1"
    assert result.executive_summary.summary == "Riesgo moderado."
    assert result.metadata.provider == "openai"
    assert result.metadata.clause_count == 2
    assert result.metadata.latency_ms >= 0.0


@pytest.mark.asyncio
async def test_analyze_filters_orphan_findings(
    fake_model: Any, test_settings: Settings
) -> None:
    service = ContractAnalysisService(model=fake_model, settings=test_settings)
    result = await service.analyze("Texto del contrato.", language="es")

    # The risk referencing the non-existent clause "C99" must be removed.
    assert all(risk.clause_id in {"C1", "C2"} for risk in result.risks)
    assert len(result.risks) == 1
