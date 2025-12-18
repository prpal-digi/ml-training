# app/guardrails/engine.py
from nemoguardrails import LLMRails, RailsConfig
from app.config.guardrails_config import NEMO_CONFIG
from app.config.llm_loader import PROVIDER, MODEL_NAME, PROVIDER_SETTINGS, get_provider_api_key
from app.llm.factory import get_llm_client
import asyncio

class GuardrailsEngine:
    def __init__(self, yaml_content: str = None, colang_content: str = None):
        yaml_content = yaml_content or NEMO_CONFIG.get("yaml_content")
        colang_content = colang_content or NEMO_CONFIG.get("colang_content")
        if yaml_content is None and colang_content is None:
            # Create a minimal rails config to avoid failures
            yaml_content = "models:\n- type: main\n  engine: openai\n  model: placeholder\n"
        config = RailsConfig.from_content(yaml_content=yaml_content, colang_content=colang_content)
        # LLMRails will use the adapter inside; we will not inject adapter directly here because
        # nemoguardrails expects to use provider model name in config; instead we rely on config.
        self.rails = LLMRails(config)

    async def generate_async(self, prompt: str):
        # wrapper to call rails.generate_async
        return await self.rails.generate_async(prompt=prompt)

    def generate(self, prompt: str):
        return self.rails.generate(prompt)
