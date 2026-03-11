from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database.factory import get_db
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.schemas.admin.onboarding_checklist import (
    OnboardingChecklistUpdate,
    OnboardingChecklistResponse,
)
from app.admin_gateway.api.v1.services.onboarding_checklist_service import (
    get_checklist_service,
    get_all_checklists_service,
    update_checklist_service,
    delete_checklist_service,
)

router = APIRouter()


@router.get("/", response_model=List[OnboardingChecklistResponse])
def get_all(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_all_checklists_service(db, current_user)


@router.get("/{checklist_id}", response_model=OnboardingChecklistResponse)
def get_one(
    checklist_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_checklist_service(db, checklist_id, current_user)


@router.put("/{checklist_id}", response_model=OnboardingChecklistResponse)
def update(
    checklist_id: int,
    data: OnboardingChecklistUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return update_checklist_service(db, checklist_id, data, current_user)


@router.delete("/{checklist_id}")
def delete(
    checklist_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return delete_checklist_service(db, checklist_id, current_user)