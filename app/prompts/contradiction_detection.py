"""Contradiction detection prompt (v1)."""

from langchain_core.prompts import ChatPromptTemplate

from app.prompts.guardrails import INJECTION_GUARD

PROMPT_VERSION = "contradiction_detection.v1"

_SYSTEM = (
    "You are a senior contract analyst. Detect contradictions between clauses: "
    "terms that are mutually inconsistent, conflicting obligations, incompatible "
    "deadlines or amounts. For each contradiction, list the involved clause ids, "
    "explain the conflict and assign a severity (low, medium, high, critical). "
    "Only report genuine contradictions. " + INJECTION_GUARD
)

_HUMAN = "Clauses (id, title and text):\n<contract>\n{clauses_block}\n</contract>"

CONTRADICTION_DETECTION_PROMPT = ChatPromptTemplate.from_messages(
    [("system", _SYSTEM), ("human", _HUMAN)]
)
