"""
Interface for all data source connectors
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from core.interfaces.job_context import JobContext

class IBaseConnector(ABC):
    """
    Contract for all external data source connections.
    """
    
    @abstractmethod
    def connect(self) -> Any:
        pass
    
    @abstractmethod
    def read(self, context: JobContext, **kwargs) -> Any:
        """
        Read data from the source.
        Returns a generic data object suitable for the engine.
        """
        pass
    
    @abstractmethod
    def write(self, data: Any, context: JobContext, **kwargs) -> None:
        """
        Write data to the sink.
        """
        pass
    
    @abstractmethod
    def close(self) -> None:
        pass
    
    @abstractmethod
    def test_connection(self) -> bool:
        pass
