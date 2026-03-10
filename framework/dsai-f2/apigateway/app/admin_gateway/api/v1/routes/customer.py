from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.schemas.admin.customer import CustomerCreate, CustomerResponse
from app.database.factory import get_db
from app.admin_gateway.api.v1.services.customer_service import register_new_customer

router = APIRouter()


@router.post("/register", response_model=CustomerResponse)
def register_customer_api(customer: CustomerCreate, db: Session = Depends(get_db)):
    return register_new_customer(db, customer)
