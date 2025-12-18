from app.llm.openai_adapter import OpenAIAdapter
from app.llm.gemini_adapter import GeminiAdapter
from app.llm.claude_adapter import ClaudeAdapter
from app.llm.huggingface_adapter import HuggingFaceAdapter

class LLMFactory:

    registry = {
        "openai": OpenAIAdapter,
        "gemini": GeminiAdapter,
        "claude": ClaudeAdapter,
        "huggingface": HuggingFaceAdapter
    }

    @staticmethod
    def get_llm_client(config: dict):
        provider = config["provider"]
        if provider not in LLMFactory.registry:
            raise ValueError(f"Unsupported LLM provider: {provider}")
        return LLMFactory.registry[provider](config)
