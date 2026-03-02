"""
Fusion Config DB operations — SQLAlchemy ORM.
"""
from sqlalchemy.orm import Session
from app.models.fusion_config import FusionConfig
from app.utils.logger import get_logger

logger = get_logger(__name__)


def get_fusion_config(db: Session, customer_id: int, environment: str) -> FusionConfig | None:
    return (
        db.query(FusionConfig)
        .filter(
            FusionConfig.customer_id  == customer_id,
            FusionConfig.environment  == environment,
            FusionConfig.status       == "ACTIVE",
        )
        .first()
    )


def get_fusion_config_by_id(db: Session, fusion_config_id: int) -> FusionConfig | None:
    return db.query(FusionConfig).filter(
        FusionConfig.fusion_config_id == fusion_config_id
    ).first()
