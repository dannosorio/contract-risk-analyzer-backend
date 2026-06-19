"""FastAPI dependency providers."""

from functools import lru_cache

from app.core.config import Settings, get_settings
from app.services.analysis_service import ContractAnalysisService


@lru_cache
def _cached_service() -> ContractAnalysisService:
    return ContractAnalysisService(settings=get_settings())


def get_settings_dependency() -> Settings:
    """Provide application settings."""
    return get_settings()


def get_analysis_service() -> ContractAnalysisService:
    """Provide the contract analysis service (singleton)."""
    return _cached_service()
