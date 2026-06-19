"""Unit tests for the swappable LLM provider layer."""

import pytest

from app.core.config import LLMProviderName, Settings
from app.core.exceptions import LLMProviderConfigError
from app.infrastructure.llm.factory import build_chat_model, get_provider
from app.infrastructure.llm.provider import (
    AnthropicProvider,
    GroqProvider,
    OpenAIProvider,
)


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        (LLMProviderName.OPENAI, OpenAIProvider),
        (LLMProviderName.ANTHROPIC, AnthropicProvider),
        (LLMProviderName.GROQ, GroqProvider),
    ],
)
def test_registry_returns_expected_provider(name: LLMProviderName, expected: type) -> None:
    assert isinstance(get_provider(name), expected)


def test_missing_api_key_raises_config_error() -> None:
    settings = Settings(llm_provider="groq", groq_api_key=None)
    with pytest.raises(LLMProviderConfigError):
        build_chat_model(settings)


@pytest.mark.parametrize(
    ("provider", "key_field", "expected_cls_name"),
    [
        ("openai", "openai_api_key", "ChatOpenAI"),
        ("anthropic", "anthropic_api_key", "ChatAnthropic"),
        ("groq", "groq_api_key", "ChatGroq"),
    ],
)
def test_build_chat_model_for_each_provider(
    provider: str, key_field: str, expected_cls_name: str
) -> None:
    settings = Settings(**{"llm_provider": provider, key_field: "test-key"})
    model = build_chat_model(settings)
    assert type(model).__name__ == expected_cls_name
