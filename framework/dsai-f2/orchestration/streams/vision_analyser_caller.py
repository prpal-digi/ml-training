from .base_async_caller import BaseAsyncCaller
from config.settings import VISION_URL


class VisionAnalyserCaller(BaseAsyncCaller):

    async def process(self, event):
        if not getattr(event, "raw_image_b64", None):
            return event

        payload = {"image_b64": event.raw_image_b64, "correlation_id": event.correlation_id}
        result = await self._call_api(VISION_URL, payload)

        if isinstance(result, dict) and result.get("extracted_text"):
            event.raw_query = (event.raw_query or "") + f" [VISUAL CONTEXT]: {result['extracted_text']}"

        event.add_analysis("VisionAnalysis", result)
        return event
