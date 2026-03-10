from sqlalchemy.orm import Session
from fastapi import HTTPException
from app.models.storage_provider_config import StorageProviderConfig
from app.models.user import User


def create_storage_provider(db: Session, data, current_user: User):
    role_names = [role.role_name for role in current_user.roles]

    if "SUPER_ADMIN" in role_names:
        if not data.customer_id:
            raise HTTPException(status_code=400, detail="customer_id required for SUPER_ADMIN")
        customer_id = data.customer_id

    elif "CUSTOMER_ADMIN" in role_names:
        customer_id = current_user.customer_id

    else:
        raise HTTPException(status_code=403, detail="Unauthorized role")

    provider = StorageProviderConfig(
        customer_id=customer_id,
        provider=data.provider,
        bucket_name=data.bucket_name,
        container_name=data.container_name,
        base_path=data.base_path,
        region=data.region,
        project_id=data.project_id,
        endpoint_url=data.endpoint_url,
        environment=data.environment
    )

    db.add(provider)
    db.commit()
    db.refresh(provider)
    return provider


def get_storage_provider(db: Session, storage_provider_id: int):
    provider = db.query(StorageProviderConfig).filter(
        StorageProviderConfig.storage_provider_id == storage_provider_id
    ).first()

    if not provider:
        raise HTTPException(status_code=404, detail="Storage provider not found")

    return provider


def get_all_storage_providers(db: Session):
    return db.query(StorageProviderConfig).all()


def update_storage_provider(db: Session, storage_provider_id: int, data):
    provider = db.query(StorageProviderConfig).filter(
        StorageProviderConfig.storage_provider_id == storage_provider_id
    ).first()

    if not provider:
        raise HTTPException(status_code=404, detail="Storage provider not found")

    for key, value in data.dict(exclude_unset=True).items():
        setattr(provider, key, value)

    db.commit()
    db.refresh(provider)
    return provider


def delete_storage_provider(db: Session, storage_provider_id: int):
    provider = db.query(StorageProviderConfig).filter(
        StorageProviderConfig.storage_provider_id == storage_provider_id
    ).first()

    if not provider:
        raise HTTPException(status_code=404, detail="Storage provider not found")

    db.delete(provider)
    db.commit()