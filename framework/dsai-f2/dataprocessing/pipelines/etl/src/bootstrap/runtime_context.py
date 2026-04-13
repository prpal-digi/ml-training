"""
RuntimeContext: The "Single Source of Truth" for the entire ETL application.
Engine-driven (SparkEngine, FlinkEngine, etc.)
"""

from typing import Dict, Any
from ..utils.logger import get_logger
from common.core.interfaces.base_engine import IDataEngine
from common.core.interfaces.job_context import JobContext

from common.core.interfaces.base_engine import IDataEngine
from common.core.interfaces.job_context import JobContext
from common.core.interfaces.connection_factory import ConnectionFactory
from common.core.interfaces.base_connector import IBaseConnector

logger = get_logger("RuntimeContext")


class RuntimeContext:
    """
    Holds the Engine abstraction and merged configuration.
    Traverses through the pipeline to provide context to each stage.
    """

    def __init__(self, job_context: JobContext, engine: IDataEngine):
        self.job_context = job_context
        self.engine = engine
        self.config = job_context.runtime_config

        # Metadata extracted from ConfigLoader's 'run_metadata'
        self.metadata = self.config.get("run_metadata", {})
        self.job_name = self.metadata.get("job_name", "unknown_job")
        self.env = self.metadata.get("env", "dev")

        logger.info(f"RuntimeContext initialized for Job: {self.job_name} ({self.env})")

    # ------------------------------------------------------------------
    # Engine Access
    # ------------------------------------------------------------------

    @property
    def data_engine(self) -> IDataEngine:
        """Returns the active data engine (SparkEngine, etc.)."""
        return self.engine

    # ------------------------------------------------------------------
    # Config Access
    # ------------------------------------------------------------------

    def get_config(self) -> Dict[str, Any]:
        """Returns the complete merged configuration dictionary."""
        return self.config

    def get_source_details(self) -> Dict[str, Any]:
        """
        Returns connection details (JDBC/S3) fetched from config/sources/.
        """
        return self.config.get("source_details", {})

    def get_job_param(self, key: str, default: Any = None) -> Any:
        """
        Helper to get specific parameters from the job's YAML.
        """
        return self.config.get(key, default)