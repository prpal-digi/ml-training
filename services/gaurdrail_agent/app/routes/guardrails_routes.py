# app/routes/guardrails_routes.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.guardrails.inference import process_input
import asyncio

router = APIRouter()

class GuardRequest(BaseModel):
    correlation_id: str
    user_id: str
    raw_query: str

class GuardResponse(BaseModel):
    correlation_id: str
    allowed: bool
    response: str = None
    details: dict = None

@router.post("/guardrails", response_model=GuardResponse)
async def guard_endpoint(req: GuardRequest):
    try:
        result = await process_input(req.raw_query)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return {
        "correlation_id": req.correlation_id,
        "allowed": result.get("allowed", False),
        "response": result.get("response"),
        "details": result.get("details")
    }
