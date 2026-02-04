# app/domain/models/collection_context.py

from dataclasses import dataclass
from typing import Optional


@dataclass
class CollectionContext:
    collection_name: str
    collection_type: str        # user | shared | temp
    tenant_id: str
    user_id: Optional[str]
    ttl_seconds: Optional[int]
    ephemeral: bool