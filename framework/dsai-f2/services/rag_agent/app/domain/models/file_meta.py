# app/domain/models/file_meta.py

from dataclasses import dataclass
from typing import Optional


@dataclass
class FileMeta:
    file_name: str
    file_type: str
    size: Optional[int]
    file_path: Optional[str]
    content: Optional[str]
    access_level: Optional[str]
    storage_provider_id: Optional[str]
