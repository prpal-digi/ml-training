from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database.factory import get_db
from app.auth.dependencies import get_current_user
from app.models.user import User
from app.schemas.admin.customer_onboarding_checklist import (
    CustomerChecklistBulkUpdate,
    CustomerChecklistBulkResponse,
    CustomerChecklistItemResponse,
)
from app.admin_gateway.api.v1.services.customer_onboarding_checklist_service import (
    get_customer_checklists_service,
    bulk_update_customer_checklist_service,
)

router = APIRouter()


@router.get("/{customer_id}", response_model=List[CustomerChecklistItemResponse])
def get_customer_checklist(
    customer_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_customer_checklists_service(db, customer_id, current_user)


@router.put("/{customer_id}", response_model=CustomerChecklistBulkResponse)
def update_customer_checklist(
    customer_id: int,
    data: CustomerChecklistBulkUpdate,

    # {
    #     "items": [
    #         { "checklist_id": 1, "status": "COMPLETED", "completion_percentage": 100 },
    #         { "checklist_id": 2, "status": "PENDING", "completion_percentage": 50 },
    #         { "checklist_id": 3, "status": "COMPLETED", "completion_percentage": 100 },
    #         { "checklist_id": 4, "status": "PENDING", "completion_percentage": 25 }
    #     ]
    # }
    
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    updated_rows = bulk_update_customer_checklist_service(db, customer_id, data, current_user)
    return {
        "updated_count": len(updated_rows),
        "items": updated_rows
    }