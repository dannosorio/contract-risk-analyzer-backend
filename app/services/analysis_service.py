"""Orchestrates the end-to-end contract analysis pipeline."""

import asyncio
import time
import uuid
from typing import TypeVar

from langchain_core.language_models import BaseChatModel
from langchain_core.runnables import Runnable
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from app.chains.clause_extraction import build_clause_extraction_chain
from app.chains.contradiction_detection import build_contradiction_detection_chain
from app.chains.executive_summary import build_executive_summary_chain
from app.chains.formatting import (
    format_catalog,
    format_clauses_block,
    format_contradictions_block,
    format_obligations_block,
    format_risks_block,
)
from app.chains.obligation_extraction import build_obligation_extraction_chain
from app.chains.risk_detection import build_risk_detection_chain
from app.core.config import LLMProviderName, Settings, get_settings
from app.core.exceptions import LLMInvocationError
from app.core.logging import get_logger
from app.infrastructure.llm.factory import build_chat_model
from app.schemas.analysis import (
    AnalysisMetadata,
    ContractAnalysisResponse,
    ExecutiveSummary,
)
from app.schemas.clause import Clause, ClauseList
from app.schemas.contradiction import ContradictionList
from app.schemas.obligation import ObligationList
from app.schemas.risk import RiskList
from app.services.risk_scoring_service import assess_risk

logger = get_logger(__name__)

T = TypeVar("T")

_PROVIDER_MODEL_FIELD: dict[LLMProviderName, str] = {
    LLMProviderName.OPENAI: "openai_model",
    LLMProviderName.ANTHROPIC: "anthropic_model",
    LLMProviderName.GROQ: "groq_model",
}


def _model_name(settings: Settings) -> str:
    return str(getattr(settings, _PROVIDER_MODEL_FIELD[settings.llm_provider]))


@retry(
    retry=retry_if_exception_type(Exception),
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=0.5, max=8),
    reraise=True,
)
async def _ainvoke(chain: Runnable, payload: dict[str, object], step: str) -> object:
    """Invoke a chain with retries, normalizing failures into domain errors."""
    try:
        return await chain.ainvoke(payload)
    except Exception:
        logger.warning("chain_invocation_retry", extra={"step": step})
        raise


class ContractAnalysisService:
    """Coordinates document analysis using the configured LLM provider."""

    def __init__(
        self, model: BaseChatModel | None = None, settings: Settings | None = None
    ) -> None:
        self._settings = settings or get_settings()
        self._model = model or build_chat_model(self._settings)

    async def analyze(self, text: str, language: str) -> ContractAnalysisResponse:
        """Run the full analysis pipeline over the contract text."""
        request_id = str(uuid.uuid4())
        started = time.perf_counter()
        log_ctx = {"request_id": request_id, "language": language}
        logger.info("analysis_started", extra=log_ctx)

        clauses = await self._extract_clauses(text, language, request_id)
        clauses_block = format_clauses_block(clauses)
        valid_ids = {clause.id for clause in clauses}

        risks, obligations, contradictions = await self._run_findings(
            clauses_block, language, request_id
        )
        risks = [r for r in risks if r.clause_id in valid_ids]
        obligations = [o for o in obligations if o.clause_id in valid_ids]
        contradictions = [
            c for c in contradictions if all(cid in valid_ids for cid in c.clause_ids)
        ]

        assessment = assess_risk(risks)

        summary = await self._summarize(
            language, assessment.band.value, assessment.score,
            risks, obligations, contradictions, request_id,
        )

        latency_ms = round((time.perf_counter() - started) * 1000.0, 2)
        logger.info(
            "analysis_completed",
            extra={**log_ctx, "latency_ms": latency_ms, "clause_count": len(clauses)},
        )

        return ContractAnalysisResponse(
            clauses=clauses,
            risks=risks,
            obligations=obligations,
            contradictions=contradictions,
            risk_assessment=assessment,
            executive_summary=summary,
            metadata=AnalysisMetadata(
                request_id=request_id,
                provider=self._settings.llm_provider.value,
                model=_model_name(self._settings),
                language=language,
                clause_count=len(clauses),
                latency_ms=latency_ms,
            ),
        )

    async def _extract_clauses(
        self, text: str, language: str, request_id: str
    ) -> list[Clause]:
        chain = build_clause_extraction_chain(self._model)
        try:
            result = await _ainvoke(
                chain, {"contract_text": text, "language": language}, "clause_extraction"
            )
        except Exception as exc:
            raise LLMInvocationError() from exc

        drafts = result.clauses if isinstance(result, ClauseList) else []
        capped = drafts[: self._settings.llm_max_clauses]
        return [
            Clause(id=f"C{index}", order=index, title=draft.title, text=draft.text)
            for index, draft in enumerate(capped, start=1)
        ]

    async def _run_findings(
        self, clauses_block: str, language: str, request_id: str
    ) -> tuple[list, list, list]:
        risk_chain = build_risk_detection_chain(self._model)
        obligation_chain = build_obligation_extraction_chain(self._model)
        contradiction_chain = build_contradiction_detection_chain(self._model)

        try:
            risk_res, obligation_res, contradiction_res = await asyncio.gather(
                _ainvoke(
                    risk_chain,
                    {"clauses_block": clauses_block, "catalog": format_catalog(),
                     "language": language},
                    "risk_detection",
                ),
                _ainvoke(
                    obligation_chain,
                    {"clauses_block": clauses_block, "language": language},
                    "obligation_extraction",
                ),
                _ainvoke(
                    contradiction_chain,
                    {"clauses_block": clauses_block, "language": language},
                    "contradiction_detection",
                ),
            )
        except Exception as exc:
            raise LLMInvocationError() from exc

        risks = risk_res.risks if isinstance(risk_res, RiskList) else []
        obligations = (
            obligation_res.obligations if isinstance(obligation_res, ObligationList) else []
        )
        contradictions = (
            contradiction_res.contradictions
            if isinstance(contradiction_res, ContradictionList)
            else []
        )
        return risks, obligations, contradictions

    async def _summarize(
        self,
        language: str,
        risk_band: str,
        risk_score: float,
        risks: list,
        obligations: list,
        contradictions: list,
        request_id: str,
    ) -> ExecutiveSummary:
        chain = build_executive_summary_chain(self._model)
        try:
            result = await _ainvoke(
                chain,
                {
                    "language": language,
                    "risk_band": risk_band,
                    "risk_score": risk_score,
                    "risks_block": format_risks_block(risks),
                    "obligations_block": format_obligations_block(obligations),
                    "contradictions_block": format_contradictions_block(contradictions),
                },
                "executive_summary",
            )
        except Exception as exc:
            raise LLMInvocationError() from exc

        if isinstance(result, ExecutiveSummary):
            return result
        return ExecutiveSummary(summary="", key_points=[])
