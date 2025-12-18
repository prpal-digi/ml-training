import requests
from app.llm.factory.LLMAdapter import LLMAdapter

class HuggingFaceAdapter(LLMAdapter):
    def __init__(self, config: dict):
        self.model = config["model_name"]
        self.api_key = config["api_key"]
        self.url = config["model_url"]

    def classify(self, text, labels):
        payload = {
            "inputs": text,
            "parameters": {
                "candidate_labels": labels,
                "multi_label": False
            }
        }
        headers = {"Authorization": f"Bearer {self.api_key}"}
        response = requests.post(f"{self.url}{self.model}", headers=headers, json=payload, timeout=15)
        response.raise_for_status()
        return response.json()

    async def generate(self, prompt: str) -> str:
        # Dummy implementation to satisfy abstract method
        return str(self.classify(prompt, []))
