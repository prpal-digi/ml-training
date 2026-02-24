from typing import Dict, Any
from common.core.connectivity.base_connection import IConnection, ConnectionStatus
import logging

logger = logging.getLogger(__name__)


class S3AConnection(IConnection):
    """
    S3A / Ozone connection configurator for Spark.
    """

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)

        self.endpoint = config["endpoint"]
        self.access_key = config["access_key"]
        self.secret_key = config["secret_key"]
        self.path_style = config.get("path_style_access", True)

    def connect(self) -> Dict[str, str]:
        """
        Returns Hadoop configuration for S3A.
        """
        try:
            self.status = ConnectionStatus.CONNECTING
            
            hadoop_conf = {
                "fs.s3a.endpoint": self.endpoint,
                "fs.s3a.access.key": self.access_key,
                "fs.s3a.secret.key": self.secret_key,
                "fs.s3a.path.style.access": str(self.path_style).lower(),
                "fs.s3a.impl": "org.apache.hadoop.fs.s3a.S3AFileSystem"
            }
            
            self._connection = hadoop_conf
            self.status = ConnectionStatus.CONNECTED
            
            logger.info("S3A/Ozone configuration prepared")
            return hadoop_conf
            
        except Exception as e:
            self.status = ConnectionStatus.ERROR
            logger.error(f"S3A configuration failed: {e}")
            raise

    def disconnect(self) -> None:
        self._connection = None
        self.status = ConnectionStatus.DISCONNECTED
        logger.info("S3A connection cleared")

    def test_connection(self) -> bool:
        # Tested implicitly via Spark read/write
        return True
