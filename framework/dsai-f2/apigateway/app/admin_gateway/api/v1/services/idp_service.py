"""
IDP Config service.
Uses get_operations() from factory — DB-agnostic.
"""
from sqlalchemy.orm import Session
from app.database.factory import get_operations
from app.common.exceptions import NotFoundException
from app.utils.logger import get_logger

logger = get_logger(__name__)


def get_idp_config(db: Session, fusion_config_id: int) -> dict:
    ops    = get_operations()
    config = ops.get_idp_config_by_fusion_id(db, fusion_config_id)
    if not config:
        raise NotFoundException(f"IDP config not found: fusion_config_id={fusion_config_id}")
    return _to_dict(config)


def add_idp_config(db: Session, data: dict) -> dict:
    ops = get_operations()
    if data.get("client_secret"):
        data["client_secret_encrypted"] = data.pop("client_secret")
    config = ops.create_idp_config(db, **data)
    return _to_dict(config)


def modify_idp_config(db: Session, idp_id: int, data: dict) -> dict:
    ops    = get_operations()
    config = ops.get_idp_config_by_id(db, idp_id)
    if not config:
        raise NotFoundException(f"IDP config not found: idp_id={idp_id}")
    if data.get("client_secret"):
        data["client_secret_encrypted"] = data.pop("client_secret")
    config = ops.update_idp_config(db, config, **data)
    return _to_dict(config)


def _to_dict(config) -> dict:
    return {
        "idp_id":           config.idp_id,
        "fusion_config_id": config.fusion_config_id,
        "provider":         config.provider,
        "protocol":         config.protocol,
        "client_id":        config.client_id,
        "issuer_url":       config.issuer_url,
        "redirect_url":     config.redirect_url,
        "scopes":           config.scopes,
        "is_enabled":       config.is_enabled,
        "created_at":       str(config.created_at) if config.created_at else None,
    }
