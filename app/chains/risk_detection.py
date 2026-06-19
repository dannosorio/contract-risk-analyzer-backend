"""Risk detection chain."""

from langchain_core.language_models import BaseChatModel
from langchain_core.runnables import Runnable

from app.prompts.risk_detection import RISK_DETECTION_PROMPT
from app.schemas.risk import RiskList


def build_risk_detection_chain(model: BaseChatModel) -> Runnable:
    """Build the LCEL chain that detects risks as structured output.

    Expected input keys: ``clauses_block``, ``catalog``, ``language``.
    """
    return RISK_DETECTION_PROMPT | model.with_structured_output(RiskList)
