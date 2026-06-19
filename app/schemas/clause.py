"""Clause schemas."""

from pydantic import BaseModel, Field


class ClauseDraft(BaseModel):
    """A clause as extracted by the LLM (before id assignment)."""

    title: str = Field(description="Short title or heading of the clause.")
    text: str = Field(description="Verbatim text of the clause.")


class ClauseList(BaseModel):
    """Structured output for the clause extraction chain."""

    clauses: list[ClauseDraft] = Field(default_factory=list)


class Clause(BaseModel):
    """A clause with a stable identifier used across the analysis."""

    id: str = Field(description="Stable clause identifier, e.g. 'C1'.")
    order: int = Field(description="1-based position of the clause in the contract.")
    title: str
    text: str
