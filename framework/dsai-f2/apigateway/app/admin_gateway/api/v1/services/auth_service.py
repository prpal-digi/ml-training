"""
Admin auth service.
Uses get_operations() from factory — DB-agnostic.
"""
from sqlalchemy.orm import Session
from app.database.factory import get_operations
from app.auth.authorization import create_access_token, create_refresh_token
from app.common.exceptions import ConflictException, UnauthorizedException
from app.utils.helpers import hash_password, verify_password
from app.utils.logger import get_logger

logger = get_logger(__name__)


def register_user(
    db: Session,
    first_name: str, last_name: str,
    username: str, email: str,
    password: str, customer_id: int = None,
) -> dict:
    ops      = get_operations()
    existing = ops.get_user_by_email(db, email)
    if existing:
        raise ConflictException("Email already registered")

    user = ops.create_user(
        db,
        first_name    = first_name,
        last_name     = last_name,
        username      = username,
        email         = email,
        password_hash = hash_password(password),
        customer_id   = customer_id,
        status        = "ACTIVE",
    )
    logger.info(f"User registered: {email}")
    return {
        "user_id":    user.user_id,
        "first_name": user.first_name,
        "last_name":  user.last_name,
        "email":      user.email,
        "status":     user.status,
    }


def login_user(db: Session, email: str, password: str) -> dict:
    ops  = get_operations()
    user = ops.get_user_by_email(db, email)

    if not user or not verify_password(password, user.password_hash):
        raise UnauthorizedException("Invalid email or password")

    if user.status != "ACTIVE":
        raise UnauthorizedException("Account is inactive")

    ops.update_last_login(db, user.user_id)

    token_data = {
        "sub":   str(user.user_id),
        "email": email,
        "role":  "admin",
    }
    return {
        "user": {
            "user_id":    user.user_id,
            "first_name": user.first_name,
            "last_name":  user.last_name,
            "email":      user.email,
        },
        "tokens": {
            "access_token":  create_access_token(token_data),
            "refresh_token": create_refresh_token(token_data),
            "token_type":    "bearer",
        },
    }
