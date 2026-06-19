"""LLM provider abstraction.

Each provider is a self-contained "plug": given the application settings it
knows how to build a configured LangChain chat model. New providers only need
to implement :class:`LLMProvider` and register themselves in the factory.
"""

from abc import ABC, abstractmethod

from langchain_core.language_models import BaseChatModel

from app.core.config import Settings
from app.core.exceptions import LLMProviderConfigError


class LLMProvider(ABC):
    """Abstract, swappable LLM provider."""

    name: str

    @abstractmethod
    def build_chat_model(self, settings: Settings) -> BaseChatModel:
        """Build a configured chat model instance for this provider."""
        raise NotImplementedError

    @staticmethod
    def _require_api_key(api_key: str | None, provider: str) -> str:
        if not api_key:
            raise LLMProviderConfigError(
                f"Missing API key for the '{provider}' LLM provider."
            )
        return api_key


class OpenAIProvider(LLMProvider):
    """OpenAI chat models."""

    name = "openai"

    def build_chat_model(self, settings: Settings) -> BaseChatModel:
        from langchain_openai import ChatOpenAI

        api_key = self._require_api_key(settings.openai_api_key, self.name)
        return ChatOpenAI(
            model=settings.openai_model,
            temperature=settings.llm_temperature,
            timeout=settings.llm_timeout_seconds,
            max_retries=settings.llm_max_retries,
            api_key=api_key,
        )


class AnthropicProvider(LLMProvider):
    """Anthropic Claude chat models."""

    name = "anthropic"

    def build_chat_model(self, settings: Settings) -> BaseChatModel:
        from langchain_anthropic import ChatAnthropic

        api_key = self._require_api_key(settings.anthropic_api_key, self.name)
        return ChatAnthropic(
            model_name=settings.anthropic_model,
            temperature=settings.llm_temperature,
            default_request_timeout=settings.llm_timeout_seconds,
            max_retries=settings.llm_max_retries,
            api_key=api_key,
        )


class GroqProvider(LLMProvider):
    """Groq-hosted open models."""

    name = "groq"

    def build_chat_model(self, settings: Settings) -> BaseChatModel:
        from langchain_groq import ChatGroq

        api_key = self._require_api_key(settings.groq_api_key, self.name)
        return ChatGroq(
            model=settings.groq_model,
            temperature=settings.llm_temperature,
            request_timeout=settings.llm_timeout_seconds,
            max_retries=settings.llm_max_retries,
            api_key=api_key,
        )
