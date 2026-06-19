"""Risk detection prompt (v1)."""

from langchain_core.prompts import ChatPromptTemplate

from app.prompts.guardrails import INJECTION_GUARD

PROMPT_VERSION = "risk_detection.v1"

_SYSTEM = (
    "You are a senior contract risk analyst. For each clause, identify the risks "
    "it poses. Classify every risk using ONLY these categories:\n{catalog}\n\n"
    "Assign a severity: low, medium, high or critical. Reference the clause by its "
    "exact id. If a clause has no relevant risk, omit it. Provide a concrete "
    "mitigation recommendation per risk. " + INJECTION_GUARD
)

_HUMAN = "Clauses (id, title and text):\n<contract>\n{clauses_block}\n</contract>"

RISK_DETECTION_PROMPT = ChatPromptTemplate.from_messages(
    [("system", _SYSTEM), ("human", _HUMAN)]
)
