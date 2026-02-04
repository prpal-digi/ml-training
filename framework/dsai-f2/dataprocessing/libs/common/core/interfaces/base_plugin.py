"""
Interface for all transformation stage plugins
"""
from abc import ABC, abstractmethod
from typing import Dict, Any
from core.interfaces.job_context import JobContext

class IBaseComponent(ABC):
    """
    Hook for all transformation stages.
    """
    
    @abstractmethod
    def execute(self, data: Any, context: JobContext) -> Any:
        """
        Transform data with full job context.
        """
        pass
    
    @abstractmethod
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """
        Validate stage-specific configuration.
        """
        pass
