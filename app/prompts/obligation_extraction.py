"""Obligation extraction prompt (v1)."""

from langchain_core.prompts import ChatPromptTemplate

from app.prompts.guardrails import INJECTION_GUARD

PROMPT_VERSION = "obligation_extraction.v1"

_SYSTEM = (
    "You are a senior contract analyst. Identify the obligations stated in each "
    "clause. For every obligation specify the obligated party, the required "
    "action, the deadline (if any) and the condition (if any). Reference the "
    "clause by its exact id. " + INJECTION_GUARD
)

_HUMAN = "Clauses (id, title and text):\n<contract>\n{clauses_block}\n</contract>"

OBLIGATION_EXTRACTION_PROMPT = ChatPromptTemplate.from_messages(
    [("system", _SYSTEM), ("human", _HUMAN)]
)
