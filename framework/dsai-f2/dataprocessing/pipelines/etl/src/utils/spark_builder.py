"""
Module for building SparkSession.
"""
from typing import Dict, Any
from pyspark.sql import SparkSession
from .logger import get_logger

logger = get_logger(__name__)

class SparkBuilder:
    """
    Builder for creating and configuring SparkSession.
    """
    
    @staticmethod
    def build(config: Dict[str, Any]) -> SparkSession:
        """
        Build and return a SparkSession.
        """
        spark_conf = config.get("spark", {})
        app_name = spark_conf.get("app_name", "DS_AI_Pipeline")
        master = spark_conf.get("master", "local[*]")
        
        builder = SparkSession.builder \
            .appName(app_name) \
            .master(master)
            
        # Apply extra configs
        extra_configs = spark_conf.get("configs", {})
        for key, value in extra_configs.items():
            builder = builder.config(key, value)
            
        logger.info(f"Initializing SparkSession with master={master}, app_name={app_name}")
        return builder.getOrCreate()
