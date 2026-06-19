"""Executive summary chain."""

from langchain_core.language_models import BaseChatModel
from langchain_core.runnables import Runnable

from app.prompts.executive_summary import EXECUTIVE_SUMMARY_PROMPT
from app.schemas.analysis import ExecutiveSummary


def build_executive_summary_chain(model: BaseChatModel) -> Runnable:
    """Build the LCEL chain that produces the executive summary.

    Expected input keys: ``risk_band``, ``risk_score``, ``risks_block``,
    ``obligations_block``, ``contradictions_block``, ``language``.
    """
    return EXECUTIVE_SUMMARY_PROMPT | model.with_structured_output(ExecutiveSummary)
