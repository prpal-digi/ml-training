from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.schemas.admin.customer import CustomerCreate, CustomerResponse, GetAllCustomerResponse
from app.database.factory import get_db
from app.admin_gateway.api.v1.services.customer_service import register_new_customer, get_all_customer_service

router = APIRouter()


@router.post("/register", response_model = CustomerResponse)
def register_customer_api(customer: CustomerCreate, db: Session = Depends(get_db)):
    return register_new_customer(db, customer)

@router.get("/get-all-customers", response_model = List[GetAllCustomerResponse])
def get_all_customer_api( db: Session = Depends(get_db)):
    return get_all_customer_service(db)
