"""
Admin gateway — Customer request/response schemas
"""
from typing import Optional
from pydantic import BaseModel, EmailStr
from datetime import datetime
from enum import Enum


class CustomerStatus(str, Enum):
    ACTIVE    = "ACTIVE"
    INACTIVE  = "INACTIVE"
    SUSPENDED = "SUSPENDED"


class CreateCustomerRequest(BaseModel):
    customer_code:   str
    customer_name:   str
    contact_email:   Optional[EmailStr] = None
    contact_address: Optional[str]      = None
    contact_phone:   Optional[str]      = None
    status:          Optional[CustomerStatus] = CustomerStatus.ACTIVE


class UpdateCustomerRequest(BaseModel):
    customer_name:   Optional[str]          = None
    contact_email:   Optional[EmailStr]     = None
    contact_address: Optional[str]          = None
    contact_phone:   Optional[str]          = None
    status:          Optional[CustomerStatus] = None


class CustomerResponse(BaseModel):
    customer_id:     int
    customer_code:   str
    customer_name:   str
    contact_email:   Optional[str]  = None
    contact_address: Optional[str]  = None
    contact_phone:   Optional[str]  = None
    status:          str
    created_at:      Optional[datetime] = None
    updated_at:      Optional[datetime] = None

    model_config = {"from_attributes": True}
