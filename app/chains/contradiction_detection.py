"""Contradiction detection chain."""

from langchain_core.language_models import BaseChatModel
from langchain_core.runnables import Runnable

from app.prompts.contradiction_detection import CONTRADICTION_DETECTION_PROMPT
from app.schemas.contradiction import ContradictionList


def build_contradiction_detection_chain(model: BaseChatModel) -> Runnable:
    """Build the LCEL chain that detects contradictions as structured output.

    Expected input keys: ``clauses_block``, ``language``.
    """
    return CONTRADICTION_DETECTION_PROMPT | model.with_structured_output(ContradictionList)
