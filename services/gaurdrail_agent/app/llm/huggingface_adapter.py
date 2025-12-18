# app/llm/huggingface_adapter.py
import httpx, json
from typing import List, Dict, Any
from .base import AsyncLLMAdapter

class HuggingFaceAdapter(AsyncLLMAdapter):
    def __init__(self, model_name: str, api_key: str = None, provider_settings: Dict[str, Any] = None):
        super().__init__(model_name, api_key, provider_settings)
        self.base = (provider_settings or {}).get("model_url", "https://api-inference.huggingface.co/models/")

    async def generate(self, prompt: str, **kwargs) -> Dict[str, Any]:
        url = self.base.rstrip("/") + "/" + self.model_name.lstrip("/")
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        payload = {"inputs": prompt}
        async with httpx.AsyncClient(timeout=20) as client:
            r = await client.post(url, headers=headers, json=payload)
            r.raise_for_status()
            j = r.json()
        # HF generation pipelines vary; try to extract text
        if isinstance(j, dict) and "error" in j:
            raise RuntimeError(j["error"])
        # For text-generation, HF often returns [{"generated_text": "..."}]
        if isinstance(j, list) and j and isinstance(j[0], dict) and "generated_text" in j[0]:
            return {"text": j[0]["generated_text"], "raw": j}
        return {"text": str(j), "raw": j}

    async def classify(self, text: str, labels: List[str]):
        url = self.base.rstrip("/") + "/" + self.model_name.lstrip("/")
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        payload = {"inputs": text, "parameters": {"candidate_labels": labels, "multi_label": False}}
        async with httpx.AsyncClient(timeout=15) as client:
            r = await client.post(url, headers=headers, json=payload)
            r.raise_for_status()
            j = r.json()
        return j
