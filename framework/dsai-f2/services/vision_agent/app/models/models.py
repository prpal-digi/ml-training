from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class FlinkEvent(BaseModel):
    """FlinkEvent-style request — file_path lives in metadata.files.filepath"""
    correlation_id: str
    user_id: str
    raw_query: str
    user_roles: List[str] = Field(default_factory=list)
    label_type: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

    def get_file_path(self) -> Optional[str]:
        """Extract file path from metadata.files.filepath"""
        try:
            return self.metadata["files"]["filepath"]
        except (KeyError, TypeError):
            return None


class VisionResponse(BaseModel):
    correlation_id: str
    extracted_text: str
    file_name: str
    file_type: str
    char_count: int
    success: bool = True
    error: Optional[str] = None