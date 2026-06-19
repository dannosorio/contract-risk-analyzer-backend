"""Contradiction schemas."""

from pydantic import BaseModel, Field

from app.domain.risk_catalog import RiskSeverity


class Contradiction(BaseModel):
    """A contradiction detected between two or more clauses."""

    clause_ids: list[str] = Field(
        description="Identifiers of the clauses that contradict each other."
    )
    explanation: str = Field(description="Why the clauses are contradictory.")
    severity: RiskSeverity = Field(description="Severity of the contradiction.")


class ContradictionList(BaseModel):
    """Structured output for the contradiction detection chain."""

    contradictions: list[Contradiction] = Field(default_factory=list)
