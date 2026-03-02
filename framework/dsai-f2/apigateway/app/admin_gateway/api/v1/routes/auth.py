from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.factory import get_db
from app.admin_gateway.api.v1.services.auth_service import register_user, login_user
from app.schemas.admin.user import RegisterRequest, LoginRequest
from app.schemas.common.common import BaseResponse

router = APIRouter()


@router.post("/register", response_model=BaseResponse)
async def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    """Register a new admin user."""
    user = register_user(
        db,
        first_name  = payload.first_name,
        last_name   = payload.last_name,
        username    = payload.username,
        email       = payload.email,
        password    = payload.password,
        customer_id = payload.customer_id,
    )
    return BaseResponse(success=True, message="Registration successful", data=user)


@router.post("/login", response_model=BaseResponse)
async def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """Admin login — returns JWT access + refresh tokens."""
    result = login_user(db, email=payload.email, password=payload.password)
    return BaseResponse(success=True, message="Login successful", data=result)
