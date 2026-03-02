"""
IDP Config DB operations — SQLAlchemy ORM.
"""
from sqlalchemy.orm import Session
from app.models.idp_config import IDPConfig
from app.utils.logger import get_logger

logger = get_logger(__name__)


def get_idp_config_by_fusion_id(db: Session, fusion_config_id: int) -> IDPConfig | None:
    return (
        db.query(IDPConfig)
        .filter(
            IDPConfig.fusion_config_id == fusion_config_id,
            IDPConfig.is_enabled       == True,
        )
        .first()
    )


def get_idp_config_by_id(db: Session, idp_id: int) -> IDPConfig | None:
    return db.query(IDPConfig).filter(IDPConfig.idp_id == idp_id).first()


def create_idp_config(db: Session, **data) -> IDPConfig:
    config = IDPConfig(**data)
    db.add(config)
    db.flush()
    db.refresh(config)
    logger.info(f"IDP config created: idp_id={config.idp_id}")
    return config


def update_idp_config(db: Session, config: IDPConfig, **data) -> IDPConfig:
    for key, value in data.items():
        setattr(config, key, value)
    db.flush()
    db.refresh(config)
    logger.info(f"IDP config updated: idp_id={config.idp_id}")
    return config
