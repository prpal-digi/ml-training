"""
Context object that carries shared resources across all pipeline stages.
"""
from pyspark.sql import SparkSession
import logging

class StageContext:
    """
    Holds environment-specific resources.
    
    Attributes:
        spark (SparkSession): The active Spark session.
        config (dict): Global configuration dictionary.
        logger (logging.Logger): Centralized logger instance.
        dimensions (dict): Cached dimension DataFrames for enrichment.
    """
    
    def __init__(self, spark: SparkSession, config: dict):
        self.spark = spark
        self.config = config
        self.logger = logging.getLogger("DataPipeline")
        self.dimensions = {}

    def set_dimension(self, name: str, df):
        """Caches a dimension DataFrame for later use in joins."""
        self.dimensions[name] = df

    def get_dimension(self, name: str):
        """Retrieves a cached dimension DataFrame."""
        return self.dimensions.get(name)