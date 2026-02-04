from app.infrastructure.llms.openai_llm import OpenAILLMProvider
from app.core.app_config import AppConfig


class LLMFactory:

    @staticmethod
    def create():
        provider = AppConfig.get().llm["provider"]

        if provider == "openai":
            return OpenAILLMProvider()

        raise ValueError(f"Unsupported LLM provider: {provider}")
