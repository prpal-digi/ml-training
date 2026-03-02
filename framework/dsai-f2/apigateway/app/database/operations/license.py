"""
License DB operations — SQLAlchemy ORM.
"""
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.models.license import License
from app.utils.logger import get_logger
from datetime import date

logger = get_logger(__name__)


def get_license_by_api_key(db: Session, api_key: str) -> License | None:
    """Returns active, non-expired license for given API key."""
    return (
        db.query(License)
        .filter(
            License.api_key == api_key,
            License.status  == "ACTIVE",
            or_(License.end_date == None, License.end_date >= date.today()),
        )
        .first()
    )


def get_license_by_customer(db: Session, customer_id: int) -> list[License]:
    return (
        db.query(License)
        .filter(License.customer_id == customer_id)
        .all()
    )


def create_license(db: Session, **data) -> License:
    license = License(**data)
    db.add(license)
    db.flush()
    db.refresh(license)
    logger.info(f"License created: license_id={license.license_id}, customer_id={license.customer_id}")
    return license


def update_license(db: Session, license: License, **data) -> License:
    for key, value in data.items():
        setattr(license, key, value)
    db.flush()
    db.refresh(license)
    return license
