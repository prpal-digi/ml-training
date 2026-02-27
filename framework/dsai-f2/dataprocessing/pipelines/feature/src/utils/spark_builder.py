from pyspark.sql import SparkSession
from src.utils.logger import Logger
from src.utils.exceptions import TransformationError

class SparkBuilder:
    """
    Handles the creation and configuration of the Spark Session.
    Supports Delta Lake and dynamic partitioning by default.
    """
    
    @staticmethod
    def get_spark_session(app_name="DSAI-Feature-Framework", env="dev"):
        """
        Creates a Spark Session based on the environment.
        """
        try:
            Logger.info(f"Initializing Spark Session for {app_name} in '{env}' mode...")
            
            builder = SparkSession.builder.appName(app_name)

            # 1. Delta Lake Configurations (Crucial for Silver/Gold layers)
            builder = (builder
                .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
                .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
                .config("spark.sql.sources.partitionOverwriteMode", "dynamic")
            )

            # 2. Environment Specific Settings
            if env == "dev":
                # Use all local CPU cores for development
                builder = builder.master("local[*]")
                Logger.info("Spark running in Local Mode.")

            spark = builder.getOrCreate()
            Logger.info(f"Spark Session established. Version: {spark.version}")
            return spark

        except Exception as e:
            Logger.error(f"Failed to start Spark: {str(e)}")
            raise TransformationError(f"Could not initialize Spark Session: {e}")