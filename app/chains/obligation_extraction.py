"""Obligation extraction chain."""

from langchain_core.language_models import BaseChatModel
from langchain_core.runnables import Runnable

from app.prompts.obligation_extraction import OBLIGATION_EXTRACTION_PROMPT
from app.schemas.obligation import ObligationList


def build_obligation_extraction_chain(model: BaseChatModel) -> Runnable:
    """Build the LCEL chain that extracts obligations as structured output.

    Expected input keys: ``clauses_block``, ``language``.
    """
    return OBLIGATION_EXTRACTION_PROMPT | model.with_structured_output(ObligationList)
