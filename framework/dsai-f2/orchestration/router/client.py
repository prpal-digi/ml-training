# router/clients.py
import asyncio
from typing import Any, Dict, Tuple
import aiohttp
import async_timeout

async def call_http(session: aiohttp.ClientSession, method: str, url: str, json_payload: Dict[str, Any], timeout_s: int = 15) -> Dict[str, Any]:
    """
    Generic HTTP caller with timeout and simple error handling.
    Returns dict: {"status":"success","result":...} or {"status":"error","error":"..."}
    """
    method = method.upper()
    try:
        with async_timeout.timeout(timeout_s):
            if method == "GET":
                async with session.get(url, params=json_payload) as resp:
                    resp.raise_for_status()
                    data = await resp.json()
                    return {"status": "success", "result": data}
            else:
                async with session.post(url, json=json_payload) as resp:
                    resp.raise_for_status()
                    data = await resp.json()
                    return {"status": "success", "result": data}
    except Exception as e:
        return {"status": "error", "error": str(e)}

async def call_rag(session: aiohttp.ClientSession, url: str, payload: Dict[str, Any], timeout_s: int) -> Dict[str, Any]:
    return await call_http(session, "POST", url, payload, timeout_s)

async def call_api(session: aiohttp.ClientSession, url: str, payload: Dict[str, Any], timeout_s: int) -> Dict[str, Any]:
    return await call_http(session, "POST", url, payload, timeout_s)

async def call_custom(session: aiohttp.ClientSession, url: str, payload: Dict[str, Any], timeout_s: int) -> Dict[str, Any]:
    return await call_http(session, "POST", url, payload, timeout_s)
