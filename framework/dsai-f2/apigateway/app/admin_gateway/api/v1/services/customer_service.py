from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.schemas.admin.customer import CustomerCreate
from app.database.operations.customer import register_customer, get_all_customer


def register_new_customer(db: Session, customer: CustomerCreate):
    """
    Handles business logic for customer registration.
    Delegates persistence to the database operations layer.
    """
    try:
        return register_customer(db, customer)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def get_all_customer_service(db: Session):

    try:
        return get_all_customer(db)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    



