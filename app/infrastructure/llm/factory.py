"""Factory and registry for swappable LLM providers."""

from langchain_core.language_models import BaseChatModel

from app.core.config import LLMProviderName, Settings, get_settings
from app.core.exceptions import LLMProviderConfigError
from app.infrastructure.llm.provider import (
    AnthropicProvider,
    GroqProvider,
    LLMProvider,
    OpenAIProvider,
)

_PROVIDER_REGISTRY: dict[LLMProviderName, LLMProvider] = {
    LLMProviderName.OPENAI: OpenAIProvider(),
    LLMProviderName.ANTHROPIC: AnthropicProvider(),
    LLMProviderName.GROQ: GroqProvider(),
}


def get_provider(name: LLMProviderName) -> LLMProvider:
    """Return the registered provider for the given name."""
    provider = _PROVIDER_REGISTRY.get(name)
    if provider is None:
        raise LLMProviderConfigError(f"Unknown LLM provider: {name}")
    return provider


def build_chat_model(settings: Settings | None = None) -> BaseChatModel:
    """Build the chat model for the configured provider (the active 'plug')."""
    settings = settings or get_settings()
    provider = get_provider(settings.llm_provider)
    return provider.build_chat_model(settings)
