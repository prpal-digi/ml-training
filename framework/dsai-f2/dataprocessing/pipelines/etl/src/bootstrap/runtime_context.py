"""
RuntimeContext: The "Single Source of Truth" for the entire Spark application.
"""
from typing import Dict, Any
from pyspark.sql import SparkSession
from ..utils.logger import get_logger

logger = get_logger("RuntimeContext")

class RuntimeContext:
    """
    Holds SparkSession and the fully merged configuration.
    Traverses through the pipeline to provide context to each stage.
    """
    
    def __init__(self, spark_session: SparkSession, full_config: Dict[str, Any]):
        self.spark = spark_session
        self.config = full_config
        
        # Metadata extracted from ConfigLoader's 'run_metadata'
        self.metadata = full_config.get('run_metadata', {})
        self.job_name = self.metadata.get('job_name', 'unknown_job')
        self.env = self.metadata.get('env', 'dev')
        
        logger.info(f"✨ RuntimeContext initialized for Job: {self.job_name} ({self.env})")

    @property
    def spark_session(self) -> SparkSession:
        """Returns the active Spark session."""
        return self.spark

    def get_config(self) -> Dict[str, Any]:
        """Returns the complete merged configuration dictionary."""
        return self.config

    def get_source_details(self) -> Dict[str, Any]:
        """
        Returns connection details (JDBC/S3) fetched from config/sources/.
        """
        return self.config.get('source_details', {})

    def get_job_param(self, key: str, default: Any = None) -> Any:
        """
        Helper to get specific parameters from the job's YAML.
        """
        return self.config.get(key, default)