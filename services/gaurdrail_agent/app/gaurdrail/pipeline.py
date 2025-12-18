# app/guardrails/pipeline.py
from typing import List, Dict, Any
from app.config import guardrails_config as _cfg  # we will create a small loader below
from app.guardrails.services.presidio_service import PresidioService
from app.guardrails.services.openai_moderation_service import OpenAIModerationService
from app.guardrails.services.gemini_safety_service import GeminiSafetyService

SERVICE_MAP = {
    "presidio": PresidioService,
    "openai_moderation": OpenAIModerationService,
    "gemini_safety": GeminiSafetyService
}

class SafetyPipeline:
    def __init__(self, enabled_services: List[str], order: List[str]):
        self.services = []
        for name in order:
            if name in enabled_services:
                cls = SERVICE_MAP.get(name)
                if cls:
                    self.services.append(cls())

    async def run(self, text: str) -> Dict[str, Any]:
        """
        Run each service; if any returns allowed=False, stop and return block info.
        """
        results = []
        for s in self.services:
            r = await s.check(text)
            results.append({"service": s.name, "result": r})
            if not r.get("allowed", True):
                return {"allowed": False, "blocking_service": s.name, "details": r, "results": results}
        return {"allowed": True, "results": results}
