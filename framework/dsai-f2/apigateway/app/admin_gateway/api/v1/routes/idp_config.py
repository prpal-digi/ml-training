from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.factory import get_db
from app.auth.dependencies import require_admin
from app.admin_gateway.api.v1.services.idp_service import get_idp_config, add_idp_config, modify_idp_config
from app.schemas.admin.idp_config import CreateIDPConfigRequest, UpdateIDPConfigRequest
from app.schemas.common.common import BaseResponse

router = APIRouter()


@router.get("/{fusion_config_id}", response_model=BaseResponse)
async def fetch_idp_config(
    fusion_config_id: int,
    db:    Session = Depends(get_db),
    admin: dict    = Depends(require_admin),
):
    config = get_idp_config(db, fusion_config_id)
    return BaseResponse(success=True, message="IDP config fetched", data=config)


@router.post("", response_model=BaseResponse)
async def create_idp_config(
    payload: CreateIDPConfigRequest,
    db:    Session = Depends(get_db),
    admin: dict    = Depends(require_admin),
):
    config = add_idp_config(db, payload.model_dump())
    return BaseResponse(success=True, message="IDP config created", data=config)


@router.patch("/{idp_id}", response_model=BaseResponse)
async def update_idp_config(
    idp_id:  int,
    payload: UpdateIDPConfigRequest,
    db:    Session = Depends(get_db),
    admin: dict    = Depends(require_admin),
):
    config = modify_idp_config(db, idp_id, payload.model_dump(exclude_none=True))
    return BaseResponse(success=True, message="IDP config updated", data=config)
