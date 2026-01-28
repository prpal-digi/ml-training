from abc import ABC, abstractmethod
from enum import Enum
from typing import Any, Dict


class ConnectionStatus(Enum):
    DISCONNECTED = "disconnected"
    CONNECTING = "connecting"
    CONNECTED = "connected"
    ERROR = "error"


class IConnection(ABC):
    """
    Base interface for all connection types.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.status = ConnectionStatus.DISCONNECTED
        self._connection = None

    @abstractmethod
    def connect(self, *args, **kwargs) -> Any:
        pass

    @abstractmethod
    def disconnect(self) -> None:
        pass

    @abstractmethod
    def test_connection(self) -> bool:
        pass

    def is_connected(self) -> bool:
        return self.status == ConnectionStatus.CONNECTED

    def get_connection(self) -> Any:
        if not self.is_connected():
            raise RuntimeError("Connection not established")
        return self._connection
