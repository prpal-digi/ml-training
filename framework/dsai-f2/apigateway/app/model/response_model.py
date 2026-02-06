from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


# Reuse RBAC model from request
class RBAC(BaseModel):
    roles: Optional[List[str]] = None
    permissions: Optional[List[str]] = None


# New ABAC structure for response
class ABAC(BaseModel):
    department: Optional[str] = None
    country: Optional[str] = None
    security_level: Optional[str] = None


# Result structure
class ResultData(BaseModel):
    forecast_values: Optional[List[float]] = None
    confidence: Optional[float] = None


class Result(BaseModel):
    summary: Optional[str] = None
    message: Optional[str] = None
    data: Optional[ResultData] = None


# Reuse file model but content remains optional base64
class FileItem(BaseModel):
    file_name: str
    file_type: str
    size: int
    content: Optional[str] = None
    url: Optional[str] = None


# Source citation info
class SourceCitation(BaseModel):
    source_id: str
    source_type: str
    title: Optional[str] = None


# ---- Main Response Model ----
class ResponseModel(BaseModel):
    correlation_id: str
    user_id: Optional[str] = None
    auth_token: Optional[str] = None

    response_timestamp: Optional[datetime] = None

    rbac: Optional[RBAC] = None
    abac: Optional[ABAC] = None

    status: str = Field(..., description="SUCCESS | FAILURE | PARTIAL")
    result_type: Optional[str] = Field(
        default=None,
        description="text | data | files | mixed"
    )

    result: Optional[Result] = None
    files: Optional[List[FileItem]] = None

    source_citations: Optional[List[SourceCitation]] = None
