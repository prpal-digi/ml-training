import requests
import json
from app.llm.factory.LLMAdapter import LLMAdapter

class GeminiAdapter(LLMAdapter):
    def __init__(self, config: dict):
        self.model_version = config.get("model_name", "gemini-pro")
        self.api_key = config.get("api_key")
        self.base_url = config.get("model_url", "https://generativelanguage.googleapis.com/v1beta/models/")
        self.timeout = config.get("timeout", 20)

        if not self.api_key:
            raise ValueError("Gemini API key missing in configuration")

    def classify(self, text, labels):
        prompt = (
            "Return only valid JSON: an array of {label, score}. "
            "Order by score desc. No explanation.\n\n"
            f"Text: '''{text}'''\nCandidate labels: {labels}"
        )

        url = f"{self.base_url}{self.model_version}:generateText"

        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": self.api_key
        }

        payload = {
            "prompt": {"text": prompt},
            "temperature": 0
        }

        r = requests.post(url, json=payload, headers=headers, timeout=self.timeout)
        r.raise_for_status()

        response = r.json()
        text_out = response["candidates"][0]["output"]

        try:
            return json.loads(text_out)
        except:
            return {"raw": text_out}
