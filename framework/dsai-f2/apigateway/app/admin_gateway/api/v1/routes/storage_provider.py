from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.factory import get_db
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.schemas.admin.storage_provider import (
    StorageProviderCreate,
    StorageProviderUpdate,
    StorageProviderResponse
)
from app.admin_gateway.api.v1.services.storage_provider_service import (
    create_storage_provider_service,
    get_storage_provider_service,
    get_all_storage_providers_service,
    update_storage_provider_service,
    delete_storage_provider_service,
)

router = APIRouter()


@router.post("/", response_model=StorageProviderResponse)
def create(
    data: StorageProviderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return create_storage_provider_service(db, data, current_user)


@router.get("/{storage_provider_id}", response_model=StorageProviderResponse)
def get_one(
    storage_provider_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_storage_provider_service(db, storage_provider_id)


@router.get("/", response_model=list[StorageProviderResponse])
def get_all(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_all_storage_providers_service(db)


@router.put("/{storage_provider_id}", response_model=StorageProviderResponse)
def update(
    storage_provider_id: int,
    data: StorageProviderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return update_storage_provider_service(db, storage_provider_id, data)


@router.delete("/{storage_provider_id}")
def delete(
    storage_provider_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return delete_storage_provider_service(db, storage_provider_id)