"""Executive summary prompt (v1)."""

from langchain_core.prompts import ChatPromptTemplate

from app.prompts.guardrails import INJECTION_GUARD

PROMPT_VERSION = "executive_summary.v1"

_SYSTEM = (
    "You are a senior contract analyst writing for business decision makers. "
    "Produce a concise executive summary of the contract's risk profile based on "
    "the structured findings provided. Be specific and actionable. Do not invent "
    "facts beyond the findings. " + INJECTION_GUARD
)

_HUMAN = (
    "Overall risk band: {risk_band} (score {risk_score}/100).\n\n"
    "Detected risks:\n{risks_block}\n\n"
    "Obligations:\n{obligations_block}\n\n"
    "Contradictions:\n{contradictions_block}"
)

EXECUTIVE_SUMMARY_PROMPT = ChatPromptTemplate.from_messages(
    [("system", _SYSTEM), ("human", _HUMAN)]
)
