"""
Customer service.
Uses get_operations() from factory — DB-agnostic.
"""
from sqlalchemy.orm import Session
from app.database.factory import get_operations
from app.common.exceptions import NotFoundException, ConflictException
from app.utils.logger import get_logger

logger = get_logger(__name__)


def list_customers(db: Session) -> list:
    ops       = get_operations()
    customers = ops.get_all_customers(db)
    return [_to_dict(c) for c in customers]


def get_customer(db: Session, customer_id: int) -> dict:
    ops      = get_operations()
    customer = ops.get_customer_by_id(db, customer_id)
    if not customer:
        raise NotFoundException(f"Customer not found: customer_id={customer_id}")
    return _to_dict(customer)


def add_customer(db: Session, data: dict) -> dict:
    ops      = get_operations()
    existing = ops.get_customer_by_code(db, data["customer_code"])
    if existing:
        raise ConflictException(f"Customer code already exists: {data['customer_code']}")
    customer = ops.create_customer(db, **data)
    return _to_dict(customer)


def modify_customer(db: Session, customer_id: int, data: dict) -> dict:
    ops      = get_operations()
    customer = ops.get_customer_by_id(db, customer_id)
    if not customer:
        raise NotFoundException(f"Customer not found: customer_id={customer_id}")
    customer = ops.update_customer(db, customer, **data)
    return _to_dict(customer)


def _to_dict(customer) -> dict:
    return {
        "customer_id":     customer.customer_id,
        "customer_code":   customer.customer_code,
        "customer_name":   customer.customer_name,
        "contact_email":   customer.contact_email,
        "contact_address": customer.contact_address,
        "contact_phone":   customer.contact_phone,
        "status":          customer.status,
        "created_at":      str(customer.created_at) if customer.created_at else None,
        "updated_at":      str(customer.updated_at) if customer.updated_at else None,
    }
