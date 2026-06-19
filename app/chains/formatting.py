"""Helpers to render structured data into prompt-friendly text blocks."""

from collections.abc import Sequence

from app.domain.risk_catalog import RISK_CATALOG
from app.schemas.clause import Clause
from app.schemas.contradiction import Contradiction
from app.schemas.obligation import Obligation
from app.schemas.risk import Risk


def format_catalog() -> str:
    """Render the risk catalog as a bullet list for the prompt."""
    lines = [
        f"- {definition.category.value}: {definition.label_es} — {definition.description}"
        for definition in RISK_CATALOG.values()
    ]
    return "\n".join(lines)


def format_clauses_block(clauses: Sequence[Clause]) -> str:
    """Render clauses with their stable ids for downstream chains."""
    return "\n\n".join(
        f"[{clause.id}] {clause.title}\n{clause.text}" for clause in clauses
    )


def format_risks_block(risks: Sequence[Risk]) -> str:
    """Render detected risks for the summary chain."""
    if not risks:
        return "None detected."
    return "\n".join(
        f"- [{risk.clause_id}] {risk.category.value} ({risk.severity.value}): {risk.description}"
        for risk in risks
    )


def format_obligations_block(obligations: Sequence[Obligation]) -> str:
    """Render obligations for the summary chain."""
    if not obligations:
        return "None detected."
    return "\n".join(
        f"- [{ob.clause_id}] {ob.obligated_party}: {ob.action}"
        + (f" (deadline: {ob.deadline})" if ob.deadline else "")
        for ob in obligations
    )


def format_contradictions_block(contradictions: Sequence[Contradiction]) -> str:
    """Render contradictions for the summary chain."""
    if not contradictions:
        return "None detected."
    return "\n".join(
        f"- {', '.join(c.clause_ids)} ({c.severity.value}): {c.explanation}"
        for c in contradictions
    )
