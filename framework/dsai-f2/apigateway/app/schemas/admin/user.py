"""
Admin gateway — User request/response schemas
"""
from typing import Optional
from pydantic import BaseModel, EmailStr, field_validator
from datetime import datetime
from enum import Enum


class UserStatus(str, Enum):
    ACTIVE   = "ACTIVE"
    INACTIVE = "INACTIVE"


class RegisterRequest(BaseModel):
    first_name:  str
    last_name:   str
    username:    str
    email:       EmailStr
    password:    str
    customer_id: Optional[int] = None

    @field_validator("password")
    @classmethod
    def password_strength(cls, v):
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


class LoginRequest(BaseModel):
    email:    EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token:  str
    refresh_token: str
    token_type:    str = "bearer"


class LoginResponse(BaseModel):
    user:   "UserResponse"
    tokens: TokenResponse


class UserResponse(BaseModel):
    user_id:     int
    customer_id: Optional[int]  = None
    first_name:  Optional[str]  = None
    last_name:   Optional[str]  = None
    username:    Optional[str]  = None
    email:       Optional[str]  = None
    status:      str
    last_login:  Optional[datetime] = None
    created_at:  Optional[datetime] = None

    model_config = {"from_attributes": True}


LoginResponse.model_rebuild()
