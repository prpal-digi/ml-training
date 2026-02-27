from src.utils.logger import Logger
from src.utils.spark_builder import SparkBuilder

class FeatureContext:
    """
    The Context object that carries SparkSession, Configs, and 
    Runtime variables across the feature pipeline.
    """

    def __init__(self, job_name, env="dev"):
        self.job_name = job_name
        self.env = env
        self.config = None
        self.spark = None
        self.start_time = None

    def initialize(self):
        """
        Initializes the entire environment for the feature job.
        """
        Logger.info(f"--- Initializing Feature Context for {self.job_name} ---")
        
        # 1. Load Configuration
        from src.bootstrap.feature_config_loader import FeatureConfigLoader
        self.config = FeatureConfigLoader.get_full_config(self.job_name, self.env)

        # 2. Build Spark Session
        self.spark = SparkBuilder.get_spark_session(
            app_name=self.job_name, 
            env=self.env
        )
        
        Logger.info("Feature Context successfully initialized.")
        return self

    def get_config(self, key_path, default=None):
        """Helper to get nested config values using dot notation."""
        keys = key_path.split('.')
        value = self.config
        try:
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default