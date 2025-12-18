# app/llm/gemini_adapter.py
import os, json, httpx
from typing import Any, Dict, List
from .base import AsyncLLMAdapter

class GeminiAdapter(AsyncLLMAdapter):
    def __init__(self, model_name: str, api_key: str = None, provider_settings: Dict[str, Any] = None):
        super().__init__(model_name, api_key, provider_settings)
        self.base = provider_settings.get("api_url") if provider_settings else None

    async def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        # Placeholder: adapt to actual Gemini/PaLM REST semantics
        if not self.base:
            raise RuntimeError("Gemini base URL not configured in provider_settings")
        payload = {"prompt": prompt, "max_output_tokens": kwargs.get("max_tokens", 512)}
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.post(self.base.rstrip("/") + "/" + self.model_name, headers=headers, json=payload)
            r.raise_for_status()
            j = r.json()
        # try to extract text from common fields
        text = j.get("output") or j.get("text") or str(j)
        return {"text": text, "raw": j}

    async def classify(self, text: str, labels: List[str]):
        prompt = (
            "Return only JSON array of {\"label\":...,\"score\":...} for candidate labels.\n"
            f"Text: '''{text}'''\nCandidate labels: {labels}"
        )
        out = await self.generate(prompt, max_tokens=300)
        try:
            return json.loads(out["text"])
        except Exception:
            import re
            m = re.search(r'(\[.*\])', out["text"], flags=re.S)
            if m:
                try:
                    return json.loads(m.group(1))
                except:
                    pass
            return {"raw": out["text"]}

    async def moderate(self, text: str) -> Dict[str, Any]:
        # If gemini has a moderation API, call it here. For now return empty safe response.
        return {"results": [], "safe": True}
