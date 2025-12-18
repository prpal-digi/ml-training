from app.llm.gemini_adapter import GeminiAdapter
from app.llm.huggingface_adapter import HuggingFaceAdapter
from app.llm.openai_adapter import OpenAIAdapter
from app.llm.claude_adapter import ClaudeAdapter


class LLMFactory:
    """
    Factory that returns the correct adapter instance based on provider.
    """

    registry = {
        "huggingface": HuggingFaceAdapter,
        "openai": OpenAIAdapter,
        "gemini": GeminiAdapter,
        "claude": ClaudeAdapter,
    }

    @staticmethod
    def get_llm_client(config):
        """
        Config is the Pydantic model or dict.
        Must contain .provider or ["provider"].
        """
        provider = getattr(config, "provider", None) or config.get("provider")

        if not provider:
            raise ValueError("Config missing 'provider' field")

        if provider not in LLMFactory.registry:
            raise ValueError(f"Unsupported provider: {provider}")

        adapter_class = LLMFactory.registry[provider]

        # Return instantiated adapter
        return adapter_class(config)
