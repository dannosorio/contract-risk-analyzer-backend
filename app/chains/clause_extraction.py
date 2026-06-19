"""Clause extraction chain."""

from langchain_core.language_models import BaseChatModel
from langchain_core.runnables import Runnable

from app.prompts.clause_extraction import CLAUSE_EXTRACTION_PROMPT
from app.schemas.clause import ClauseList


def build_clause_extraction_chain(model: BaseChatModel) -> Runnable:
    """Build the LCEL chain that extracts clauses as structured output.

    Expected input keys: ``contract_text``, ``language``.
    """
    return CLAUSE_EXTRACTION_PROMPT | model.with_structured_output(ClauseList)
