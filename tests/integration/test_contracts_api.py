"""Integration tests for the API (LLM dependency mocked)."""

from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.api.dependencies import get_analysis_service
from app.main import create_app
from app.services.analysis_service import ContractAnalysisService


@pytest.fixture
def client(fake_model: Any, test_settings: Any) -> TestClient:
    app = create_app()
    service = ContractAnalysisService(model=fake_model, settings=test_settings)
    app.dependency_overrides[get_analysis_service] = lambda: service
    return TestClient(app)


def test_health(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_analyze_text_returns_full_analysis(client: TestClient) -> None:
    response = client.post(
        "/v1/contracts/analyze-text",
        json={"text": "El cliente pagará en 30 días.", "language": "es"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["metadata"]["provider"] == "openai"
    assert "risk_assessment" in body
    assert body["executive_summary"]["summary"] == "Riesgo moderado."


def test_analyze_text_requires_non_empty_text(client: TestClient) -> None:
    response = client.post("/v1/contracts/analyze-text", json={"text": ""})
    assert response.status_code == 422


def test_analyze_file_rejects_unsupported_type(client: TestClient) -> None:
    response = client.post(
        "/v1/contracts/analyze",
        files={"file": ("contract.exe", b"binary", "application/octet-stream")},
    )
    assert response.status_code == 415


def test_analyze_file_txt_ok(client: TestClient) -> None:
    response = client.post(
        "/v1/contracts/analyze",
        files={"file": ("contract.txt", "El cliente pagará.".encode(), "text/plain")},
    )
    assert response.status_code == 200
    assert response.json()["metadata"]["clause_count"] == 2
