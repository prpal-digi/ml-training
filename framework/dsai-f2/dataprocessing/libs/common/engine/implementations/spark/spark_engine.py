from typing import Any, Dict, Optional
import logging
from pyspark.sql import DataFrame
import pyspark.sql.functions as F

from common.core.interfaces.base_engine import IDataEngine
from common.config.engine.spark_config import SparkConfig, S3Config
from common.engine.implementations.spark.spark_session_builder import SparkSessionFactory
from common.core.utils.config_loader import ConfigLoader

logger = logging.getLogger(__name__)

class SparkEngine(IDataEngine):
    """
    Production-grade Spark Engine implementation using Delta Lake and Structured Streaming.
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize the engine with optional configuration path.
        Does NOT start Spark immediately (lazy initialization).
        """
        self.config_path = config_path
        self._session = None
        self._config: Optional[SparkConfig] = None
        
    def initialize(self) -> None:
        """
        Start the Spark Session with all configured extensions (Delta, S3A, etc).
        """
        logger.info("Initializing Spark Engine...")
        
        # 1. Load Configuration (YAML -> Object)
        if self.config_path:
            raw_config = ConfigLoader.load_yaml(self.config_path)
            
            # Support both flat and nested 'spark' structure
            spark_config = raw_config.get("spark", raw_config)
            
            # Parse raw dict into typed config
            s3_conf = S3Config(**spark_config.get("s3", {})) if "s3" in spark_config else None
            
            self._config = SparkConfig(
                app_name=spark_config.get("app_name", "dsai-spark-app"),
                master=spark_config.get("master", "local[*]"),
                enable_delta=spark_config.get("enable_delta", True),
                enable_kafka=spark_config.get("enable_kafka", True),
                enable_s3a=spark_config.get("enable_s3a", True),
                packages=spark_config.get("packages", []),
                s3_config=s3_conf,
                # Support 'spark_conf' (legacy) or 'configs' (user preference)
                extra_configs=spark_config.get("configs", spark_config.get("spark_conf", {}))
            )
        else:
            # Defaults for local dev
            self._config = SparkConfig()
            
        # 2. delegate to factory
        self._session = SparkSessionFactory.get_session(self._config)
        logger.info(f"Spark Version: {self._session.version}")
        
    def stop(self) -> None:
        if self._session:
            self._session.stop()
            self._session = None
            logger.info("Spark Engine Stopped")

    def request_resources(self, config: Dict[str, Any]) -> None:
        """
        Dynamic Allocation Hook (YARN/K8s specific).
        For local/standalone, this might be a no-op or log message.
        """
        # Example: Request more executors via Spark Context if dynamic allocation is manual
        # self._session.sparkContext.requestExecutors(num_executors)
        logger.info(f"Resource request received: {config} (Not fully implemented for local mode)")

    def read(self, source_type: str, source_config: Dict[str, Any]) -> DataFrame:
        """
        Generic read method supporting Batch and Stream.
        """
        if not self._session:
            self.initialize()
            
        reader = self._session.read
        
        if source_config.get("streaming", False):
            reader = self._session.readStream
            
        format_type = source_config.get("format", "parquet")
        options = source_config.get("options", {})
        
        if source_type == "delta":
            format_type = "delta"
        elif source_type == "kafka":
            format_type = "kafka"
            
        logger.info(f"Reading from {source_type} ({format_type})")
        df = reader.format(format_type).options(**options).load(source_config.get("path"))
        return df
    
    def write(self, data: DataFrame, target_type: str, target_config: Dict[str, Any]) -> None:
        """
        Generic write method supporting Batch and Stream (Delta/Kafka/Parquet).
        """
        if not self._session:
            self.initialize()
            
        mode = target_config.get("mode", "append")
        format_type = target_config.get("format", "parquet")
        options = target_config.get("options", {})
        path = target_config.get("path")
        
        writer = data.write
        
        if data.isStreaming:
            writer = data.writeStream
            # Streaming specific options
            checkpoint = target_config.get("checkpoint_location")
            if checkpoint:
                writer = writer.option("checkpointLocation", checkpoint)
            
            trigger = target_config.get("trigger", {"processingTime": "5 seconds"})
            writer = writer.trigger(**trigger)
        else:
            writer = writer.mode(mode)
            
        if target_type == "delta":
            format_type = "delta"
        elif target_type == "kafka":
            format_type = "kafka"
            
        logger.info(f"Writing to {target_type} ({format_type}) at {path}")
        
        if path:
            writer.format(format_type).options(**options).save(path)
        else:
            # For table-based writes (saveAsTable)
            table_name = target_config.get("table_name")
            if table_name:
                writer.format(format_type).options(**options).saveAsTable(table_name)
    
    def execute_sql(self, query: str) -> DataFrame:
        if not self._session:
            self.initialize()
        return self._session.sql(query)
