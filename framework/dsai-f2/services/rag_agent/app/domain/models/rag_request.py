# app/domain/models/rag_request.py

from dataclasses import dataclass
from typing import List, Optional
from .file_meta import FileMeta


@dataclass
class RAGRequest:
    correlation_id: str
    tenant_id: str
    user_id: str
    user_name: Optional[str]
    user_email: Optional[str]

    query: Optional[str]
    files: List[FileMeta]
    conversation_type: Optional[str]

    persist: bool
    request_type: str  # injection | retrieval | mixed

    raw_payload: dict  # for audit/debug only
    # Used for injection
   

@dataclass
class RagFile:
    file_name: str
    file_type: str
    access_level: str = "private"

    # Optional content sources
    file_path: Optional[str] = None
    content: Optional[str] = None

    # Storage / future use
    storage_provider_id: Optional[str] = None
