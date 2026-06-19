"""Clause extraction prompt (v1)."""

from langchain_core.prompts import ChatPromptTemplate

from app.prompts.guardrails import INJECTION_GUARD

PROMPT_VERSION = "clause_extraction.v1"

_SYSTEM = (
    "You are a senior contract analyst. Extract the individual clauses from the "
    "contract. Each clause must keep its verbatim text and a short descriptive "
    "title. Do not summarize or merge unrelated clauses. " + INJECTION_GUARD
)

_HUMAN = "<contract>\n{contract_text}\n</contract>"

CLAUSE_EXTRACTION_PROMPT = ChatPromptTemplate.from_messages(
    [("system", _SYSTEM), ("human", _HUMAN)]
)
