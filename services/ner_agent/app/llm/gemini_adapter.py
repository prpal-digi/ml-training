from google import genai
import json
from app.model.models import ExtractedEntities  # <-- your schema


class GeminiAdapter:
    def __init__(self, config):
        self.config = config

        provider_cfg = config.gemini
        print("[DEBUG] Gemini Config:", provider_cfg.model_name, provider_cfg.api_key)
        if provider_cfg is None:
            raise ValueError("Gemini provider config is missing")

        self.model_name = provider_cfg.model_name
        self.api_key = provider_cfg.api_key

        if not self.api_key:
            raise ValueError("Gemini API key missing")

        # 🔥 Your original client usage
        self.client = genai.Client(api_key=self.api_key)

    def predict(self, text: str) -> dict:
        try:
            # 🔥 your original system instruction (unchanged)
            system_instruction = (
                "You are an expert Named Entity Recognition (NER) system. "
                "Your task is to analyze the provided text Extract entities when present. If uncertain, return an empty list for that field."

                "according to the required JSON schema. If an entity type is not found, "
                "return an empty list for that field."
            )

            prompt = f"Extract all named entities from the following text:\n\n---\nText: {text}"

            # 🔥 EXACTLY your call — NOTHING changed
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=[prompt],
                config=genai.types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    response_mime_type="application/json",
                    response_schema=ExtractedEntities,
                ),
            )

            return json.loads(response.text)

        except Exception as e:
            print(f"[❌ Gemini Inference Error]: {e}")
            raise e
