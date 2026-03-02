from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.factory import get_db
from app.auth.dependencies import require_admin
from app.admin_gateway.api.v1.services.customer_service import (
    list_customers, get_customer, add_customer, modify_customer
)
from app.schemas.admin.customer import CreateCustomerRequest, UpdateCustomerRequest
from app.schemas.common.common import BaseResponse

router = APIRouter()


@router.get("", response_model=BaseResponse)
async def fetch_customers(
    db:    Session = Depends(get_db),
    admin: dict    = Depends(require_admin),
):
    customers = list_customers(db)
    return BaseResponse(success=True, message="Customers fetched", data=customers)


@router.get("/{customer_id}", response_model=BaseResponse)
async def fetch_customer(
    customer_id: int,
    db:    Session = Depends(get_db),
    admin: dict    = Depends(require_admin),
):
    customer = get_customer(db, customer_id)
    return BaseResponse(success=True, message="Customer fetched", data=customer)


@router.post("", response_model=BaseResponse)
async def create_customer_route(
    payload: CreateCustomerRequest,
    db:    Session = Depends(get_db),
    admin: dict    = Depends(require_admin),
):
    customer = add_customer(db, payload.model_dump())
    return BaseResponse(success=True, message="Customer created", data=customer)


@router.patch("/{customer_id}", response_model=BaseResponse)
async def update_customer_route(
    customer_id: int,
    payload: UpdateCustomerRequest,
    db:    Session = Depends(get_db),
    admin: dict    = Depends(require_admin),
):
    customer = modify_customer(db, customer_id, payload.model_dump(exclude_none=True))
    return BaseResponse(success=True, message="Customer updated", data=customer)
