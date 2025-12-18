# app/guardrails/inference.py
from app.config.llm_loader import PROVIDER, MODEL_NAME, PROVIDER_SETTINGS, get_provider_api_key
from app.config.guardrails_config import ENABLED_SERVICES, SERVICE_ORDER, NEMO_CONFIG
from app.llm.factory import get_llm_client
from app.guardrails.pipeline import SafetyPipeline
from app.guardrails.engine import GuardrailsEngine
import asyncio

# Build pipeline using enabled services and configured order
_enabled = list(ENABLED_SERVICES)
_pipeline = SafetyPipeline(enabled_services=_enabled, order=SERVICE_ORDER)
_engine = GuardrailsEngine(yaml_content=NEMO_CONFIG.get("yaml_content"), colang_content=NEMO_CONFIG.get("colang_content"))

async def process_input(user_input: str) -> dict:
    # 1) run safety pipeline
    safety = await _pipeline.run(user_input)
    if not safety.get("allowed", True):
        return {"allowed": False, "reason": "blocked_by_safety", "details": safety}

    # 2) All safe -> call guardrails engine to generate a response via chosen LLM (configured in nemoguardrails content)
    out = await _engine.generate_async(user_input)
    return {"allowed": True, "response": out}
