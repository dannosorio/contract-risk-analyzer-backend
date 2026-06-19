"""Top-level analysis request/response schemas."""

from pydantic import BaseModel, Field

from app.domain.risk_catalog import RiskBand, RiskCategory
from app.schemas.clause import Clause
from app.schemas.contradiction import Contradiction
from app.schemas.obligation import Obligation
from app.schemas.risk import Risk


class TextAnalysisRequest(BaseModel):
    """Request body for analyzing raw contract text."""

    text: str = Field(min_length=1, description="Raw contract text to analyze.")
    language: str = Field(
        default="es", description="Output language for the analysis (ISO 639-1)."
    )


class ExecutiveSummary(BaseModel):
    """Structured output of the executive summary chain."""

    summary: str = Field(description="Executive summary of the contract risk profile.")
    key_points: list[str] = Field(
        default_factory=list, description="Most relevant bullet points."
    )


class CategoryRiskBreakdown(BaseModel):
    """Per-category contribution to the overall risk score."""

    category: RiskCategory
    label: str
    risk_count: int
    score: float = Field(description="Category contribution to the score (0-100).")


class RiskAssessment(BaseModel):
    """Deterministic aggregated risk assessment."""

    score: float = Field(description="Overall risk score from 0 (low) to 100 (critical).")
    band: RiskBand
    total_risks: int
    breakdown: list[CategoryRiskBreakdown] = Field(default_factory=list)


class AnalysisMetadata(BaseModel):
    """Observability metadata attached to the response."""

    request_id: str
    provider: str
    model: str
    language: str
    clause_count: int
    latency_ms: float


class ContractAnalysisResponse(BaseModel):
    """Full contract analysis result."""

    clauses: list[Clause]
    risks: list[Risk]
    obligations: list[Obligation]
    contradictions: list[Contradiction]
    risk_assessment: RiskAssessment
    executive_summary: ExecutiveSummary
    metadata: AnalysisMetadata
