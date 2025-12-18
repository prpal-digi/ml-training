# app/llm/openai_adapter.py
import os, json, httpx
from typing import List, Dict, Any
from .base import AsyncLLMAdapter

OPENAI_CHAT_URL = "https://api.openai.com/v1/chat/completions"
OPENAI_MOD_URL = "https://api.openai.com/v1/moderations"

class OpenAIAdapter(AsyncLLMAdapter):
    def __init__(self, model_name: str, api_key: str = None, provider_settings: Dict[str, Any] = None):
        super().__init__(model_name, api_key, provider_settings)

    async def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {
            "model": self.model_name,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": kwargs.get("temperature", 0.0),
            "max_tokens": kwargs.get("max_tokens", 500)
        }
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.post(OPENAI_CHAT_URL, headers=headers, json=payload)
            r.raise_for_status()
            j = r.json()
        # try extract content
        try:
            content = j["choices"][0]["message"]["content"]
        except Exception:
            content = json.dumps(j)
        return {"text": content, "raw": j}

    async def classify(self, text: str, labels: List[str]):
        # Use OpenAI to perform zero-shot classification by prompting for JSON array
        prompt = (
            "Return only valid JSON array of objects {\"label\":..., \"score\":...} where score is 0..1.\n"
            f"Text: '''{text}'''\nCandidate labels: {labels}"
        )
        out = await self.generate(prompt, max_tokens=300)
        # best effort parse JSON
        try:
            parsed = json.loads(out["text"])
            return parsed
        except Exception:
            import re
            m = re.search(r'(\[.*\])', out["text"], flags=re.S)
            if m:
                try:
                    return json.loads(m.group(1))
                except Exception:
                    pass
            return {"raw": out["text"]}

    async def moderate(self, text: str) -> Dict[str, Any]:
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {"input": text}
        async with httpx.AsyncClient(timeout=10) as client:
            r = await client.post(OPENAI_MOD_URL, headers=headers, json=payload)
            r.raise_for_status()
            return r.json()
