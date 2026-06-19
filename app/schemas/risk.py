"""Risk schemas."""

from pydantic import BaseModel, Field

from app.domain.risk_catalog import RiskCategory, RiskSeverity


class Risk(BaseModel):
    """A risk detected in a specific clause."""

    clause_id: str = Field(description="Identifier of the clause the risk belongs to.")
    category: RiskCategory = Field(description="Risk category from the catalog.")
    severity: RiskSeverity = Field(description="Severity assigned to this risk.")
    description: str = Field(description="Why this clause is risky.")
    recommendation: str | None = Field(
        default=None, description="Suggested mitigation or negotiation point."
    )


class RiskList(BaseModel):
    """Structured output for the risk detection chain."""

    risks: list[Risk] = Field(default_factory=list)
