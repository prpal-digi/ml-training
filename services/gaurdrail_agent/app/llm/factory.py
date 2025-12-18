# app/llm/factory.py
from typing import Dict, Any
from .openai_adapter import OpenAIAdapter
from .gemini_adapter import GeminiAdapter
from .huggingface_adapter import HuggingFaceAdapter

_ADAPTERS = {
    "openai": OpenAIAdapter,
    "gemini": GeminiAdapter,
    "huggingface": HuggingFaceAdapter
}

def get_llm_client(provider: str, model_name: str, api_key: str = None, provider_settings: Dict[str, Any] = None):
    key = provider.lower()
    if key not in _ADAPTERS:
        raise ValueError(f"Unsupported provider: {provider}")
    cls = _ADAPTERS[key]
    return cls(model_name=model_name, api_key=api_key, provider_settings=provider_settings or {})
