"""
Immutable job context for end-to-end tracing
"""
from dataclasses import dataclass, field, replace
from datetime import datetime
from typing import Dict, Any, Optional
import uuid

@dataclass(frozen=True)
class JobContext:
    """
    Immutable job identity shared across the entire framework.
    This is the "golden thread" for tracing execution.
    """
    
    job_id: str
    batch_id: str
    domain_id: str
    source_id: str
    
    job_type: str
    source_type: str
    engine_type: str
    execution_mode: str
    
    started_at: datetime = field(default_factory=datetime.utcnow)
    
    trace_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    parent_job_id: Optional[str] = None
    user_id: Optional[str] = None
    
    data_date: Optional[str] = None
    watermark_column: Optional[str] = None
    watermark_value: Optional[str] = None
    
    config_version: str = "v1"
    
    retry_count: int = 0
    checkpoint_enabled: bool = True
    
    def with_retry(self) -> 'JobContext':
        """Create a new context for retry with incremented count"""
        return replace(
            self,
            job_id=str(uuid.uuid4()),
            retry_count=self.retry_count + 1
        )
    
    def get_log_prefix(self) -> str:
        """Standardized log prefix"""
        return f"[{self.job_id}][{self.domain_id}][{self.source_id}]"
class JobType:
    BATCH = "batch"
    STREAMING = "streaming"

class SourceType:
    JDBC = "jdbc"
    API = "api"
    FILE = "file"
