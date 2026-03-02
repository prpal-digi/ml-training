"""
Customer DB operations — SQLAlchemy ORM.
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_
from app.models.customer import Customer
from app.models.license import License
from app.models.user import User
from app.utils.logger import get_logger

logger = get_logger(__name__)


def validate_tenant_and_user(
    db: Session, tenant_code: str, username: str, api_key: str
) -> dict | None:
    """
    Validates tenant, user and API key in one query.
    Returns {user_id, customer_id} or None if invalid.
    """
    result = (
        db.query(User.user_id, Customer.customer_id)
        .join(Customer, User.customer_id == Customer.customer_id)
        .join(License, License.customer_id == Customer.customer_id)
        .filter(
            Customer.customer_code == tenant_code,
            User.username          == username,
            License.api_key        == api_key,
            License.status         == "ACTIVE",
            User.status            == "ACTIVE",
        )
        .first()
    )
    if result:
        logger.info(f"Tenant validated: tenant={tenant_code}, user={username}")
        return {"user_id": result.user_id, "customer_id": result.customer_id}
    logger.warning(f"Validation failed: tenant={tenant_code}, user={username}")
    return None


def get_customer_by_api_key(db: Session, api_key: str) -> Customer | None:
    """Returns active customer for a given API key."""
    return (
        db.query(Customer)
        .join(License, License.customer_id == Customer.customer_id)
        .filter(
            License.api_key == api_key,
            License.status  == "ACTIVE",
            Customer.status == "ACTIVE",
        )
        .first()
    )


def get_customer_by_id(db: Session, customer_id: int) -> Customer | None:
    return db.query(Customer).filter(Customer.customer_id == customer_id).first()


def get_all_customers(db: Session) -> list[Customer]:
    return db.query(Customer).order_by(Customer.created_at.desc()).all()


def get_customer_by_code(db: Session, customer_code: str) -> Customer | None:
    return db.query(Customer).filter(Customer.customer_code == customer_code).first()


def create_customer(db: Session, **data) -> Customer:
    customer = Customer(**data)
    db.add(customer)
    db.flush()
    db.refresh(customer)
    logger.info(f"Customer created: customer_id={customer.customer_id}, code={customer.customer_code}")
    return customer


def update_customer(db: Session, customer: Customer, **data) -> Customer:
    for key, value in data.items():
        setattr(customer, key, value)
    db.flush()
    db.refresh(customer)
    logger.info(f"Customer updated: customer_id={customer.customer_id}")
    return customer
