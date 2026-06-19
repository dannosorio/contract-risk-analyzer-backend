"""Obligation schemas."""

from pydantic import BaseModel, Field


class Obligation(BaseModel):
    """An obligation identified within a clause."""

    clause_id: str = Field(description="Identifier of the clause the obligation belongs to.")
    obligated_party: str = Field(description="Party that must perform the action.")
    action: str = Field(description="What the obligated party must do.")
    deadline: str | None = Field(
        default=None, description="Time frame or due date, if stated."
    )
    condition: str | None = Field(
        default=None, description="Condition under which the obligation applies."
    )


class ObligationList(BaseModel):
    """Structured output for the obligation extraction chain."""

    obligations: list[Obligation] = Field(default_factory=list)
