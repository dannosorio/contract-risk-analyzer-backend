"""Contract analysis endpoints (thin: orchestration only)."""

from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.api.dependencies import get_analysis_service, get_settings_dependency
from app.core.config import Settings
from app.core.exceptions import FileTooLargeError
from app.schemas.analysis import ContractAnalysisResponse, TextAnalysisRequest
from app.services.analysis_service import ContractAnalysisService
from app.services.document_service import extract_text

router = APIRouter(prefix="/contracts", tags=["contracts"])


@router.post("/analyze", response_model=ContractAnalysisResponse)
async def analyze_contract_file(
    settings: Annotated[Settings, Depends(get_settings_dependency)],
    service: Annotated[ContractAnalysisService, Depends(get_analysis_service)],
    file: Annotated[UploadFile, File(description="Contract file (.pdf, .docx, .txt).")],
    language: Annotated[str | None, Form()] = None,
) -> ContractAnalysisResponse:
    """Analyze an uploaded contract file."""
    data = await file.read()
    if len(data) > settings.max_upload_bytes:
        raise FileTooLargeError()

    text = extract_text(file.filename or "upload", data)
    return await service.analyze(text, language or settings.default_output_language)


@router.post("/analyze-text", response_model=ContractAnalysisResponse)
async def analyze_contract_text(
    payload: TextAnalysisRequest,
    service: Annotated[ContractAnalysisService, Depends(get_analysis_service)],
) -> ContractAnalysisResponse:
    """Analyze raw contract text."""
    return await service.analyze(payload.text, payload.language)
