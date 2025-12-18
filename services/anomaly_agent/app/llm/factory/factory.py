from typing import Dict
from ..openai_adapter import OpenAIAdapter
from ..gemini_adapter import GeminiAdapter
from ..claude_adapter import ClaudeAdapter
from .base import LLMAdapter

class LLMFactory:
    registry: Dict[str, type] = {
        "openai": OpenAIAdapter,
        "gemini": GeminiAdapter,
        "claude": ClaudeAdapter,
    }

    @staticmethod
    def get_llm_client(provider: str, model_version: str) -> LLMAdapter:
        provider_key = provider.lower()
        if provider_key not in LLMFactory.registry:
            raise ValueError(f"Unsupported LLM provider: {provider}")
        cls = LLMFactory.registry[provider_key]
        return cls(model_version)
