import asyncio
import httpx
from pyflink.datastream import RuntimeContext

from config.settings import HTTP_TIMEOUT

class BaseAsyncCaller:
    """Base class for all asynchronous agent calls using asyncio (Flink 2.x compatible)."""

    def open(self, runtime_context: RuntimeContext):
        self.client = httpx.AsyncClient(timeout=HTTP_TIMEOUT)

    async def _call_api(self, url: str, payload: dict) -> dict:
        try:
            response = await self.client.post(url, json=payload)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            return {"error": str(e), "status_code": e.response.status_code if e.response else 500}
        except Exception as e:
            return {"error": str(e)}

    async def process(self, event):
        """Override in subclass for async API logic."""
        raise NotImplementedError

    def close(self):
        try:
            asyncio.get_event_loop().run_until_complete(self.client.aclose())
        except Exception:
            pass
