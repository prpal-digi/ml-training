import requests
from fastapi import HTTPException
from app.llm.factory.base import LLMAdapter

class HuggingFaceAdapter(LLMAdapter):

    async def analyze_sentiment(self, text: str):
        model_conf = self.config["huggingface"]
        api_key = model_conf["api_key"]

        url = f"{model_conf['model_url']}{model_conf['model_name']}"
        headers = {"Authorization": f"Bearer {api_key}"}
        payload = {"inputs": text}

        try:
            res = requests.post(url, headers=headers, json=payload, timeout=10)
            res.raise_for_status()
            return res.json()
        except Exception as e:
            raise HTTPException(status_code=503, detail=str(e))
