from typing import List

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.factory import get_db
from app.auth.dependencies import get_current_user
from app.schemas.admin.fileUpload_policies import FileUplaodCreateRequest, FileUplaodCreateResponse
from app.admin_gateway.api.v1.services.fileUpload_Policies_service import (
    create_fileUpload_Policies_service,
    get_fileUpload_PoliciesByCustomerId_service,
    get_fileUpload_PoliciesByPolicyId_service,
    get_all_fileUpload_Policies_service,
    update_fileUpload_Policies_service,
    delete_fileUpload_Policies_service,
)


router = APIRouter()

@router.post("/create", response_model=FileUplaodCreateResponse, status_code=status.HTTP_201_CREATED)
def create_File_Uplaod_Policies(
    payload: FileUplaodCreateRequest,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    return create_fileUpload_Policies_service(db, current_user.customer_id, payload)

@router.get("/getAllPrinciples",response_model=List[FileUplaodCreateResponse],status_code=status.HTTP_200_OK)
def getAll_FileUpload_Policies(
    db: Session = Depends(get_db),
):
    return get_all_fileUpload_Policies_service(db)

@router.get("/getPoliciesByCustomerId",response_model=List[FileUplaodCreateResponse],status_code=status.HTTP_200_OK)
def get_FileUploadPoliciesByCustomerId(
    db:Session=Depends(get_db),
    current_user=Depends(get_current_user),
):
    return get_fileUpload_PoliciesByCustomerId_service(db,current_user.customer_id)

@router.get("/getPolicyByPolicyId", response_model=List[FileUplaodCreateResponse],status_code=status.HTTP_200_OK)
def getPolicyByPolicyId(
    policy_id: int,
    db:Session=Depends(get_db),
):
    return get_fileUpload_PoliciesByPolicyId_service(db,policy_id)

@router.put("/updatePolicyById", response_model=FileUplaodCreateResponse, status_code=status.HTTP_200_OK)
def updatePolicyById(
    payload:FileUplaodCreateRequest,
    policyId :int,
    db:Session = Depends(get_db),
):
    return update_fileUpload_Policies_service(payload,policyId,db)

@router.delete("/deletePolicyById", status_code=status.HTTP_200_OK)
def delete_policy_by_id(
    policyId: int,
    db: Session = Depends(get_db)
):
    return delete_fileUpload_Policies_service(db, policyId)