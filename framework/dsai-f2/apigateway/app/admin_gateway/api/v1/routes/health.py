from fastapi import APIRouter

router = APIRouter()


@router.get("")
async def health_check():
    """Admin gateway health check."""
    return {"status": "healthy", "gateway": "admin"}
