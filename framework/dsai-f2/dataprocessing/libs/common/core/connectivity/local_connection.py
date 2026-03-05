from typing import Dict, Any
from pathlib import Path
from common.core.connectivity.base_connection import IConnection, ConnectionStatus
import logging

logger = logging.getLogger(__name__)


class LocalConnection(IConnection):
    """
    Local filesystem connection configurator.
    Used for local data lake storage.
    """

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.base_path = config.get("base_path")

        if not self.base_path:
            raise ValueError("LocalConnection requires 'base_path'")

    def connect(self) -> Dict[str, Any]:
        try:
            self.status = ConnectionStatus.CONNECTING

            path = Path(self.base_path)

            # Create directory if not exists
            path.mkdir(parents=True, exist_ok=True)

            self._connection = {
                "base_path": str(path.resolve())
            }

            self.status = ConnectionStatus.CONNECTED

            logger.info(f"Local storage ready at {path}")

            return self._connection

        except Exception as e:
            self.status = ConnectionStatus.ERROR
            logger.error(f"Local connection failed: {e}")
            raise

    def disconnect(self) -> None:
        self._connection = None
        self.status = ConnectionStatus.DISCONNECTED
        logger.info("Local connection closed")

    def test_connection(self) -> bool:
        try:
            path = Path(self.base_path)
            return path.exists()
        except Exception:
            return False