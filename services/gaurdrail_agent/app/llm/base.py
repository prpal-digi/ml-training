# app/llm/base.py
from abc import ABC, abstractmethod
from typing import Any, Dict

class AsyncLLMAdapter(ABC):
    def __init__(self, model_name: str, api_key: str = None, provider_settings: Dict[str, Any] = None):
        self.model_name = model_name
        self.api_key = api_key
        self.provider_settings = provider_settings or {}

    @abstractmethod
    async def generate(self, prompt: str, **kwargs) -> Dict:
        """
        Generate a response. Return dict with at least {'text': str}.
        """
        raise NotImplementedError

    @abstractmethod
    async def classify(self, text: str, labels):
        """
        Optional: zero-shot classification or similar. Returns provider-specific object.
        """
        raise NotImplementedError
