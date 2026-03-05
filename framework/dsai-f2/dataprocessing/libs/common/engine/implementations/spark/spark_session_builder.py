from pyspark.sql import SparkSession
from pyspark import SparkConf
import os
import logging
from typing import Dict, Any, List, Optional
from common.config.engine.spark_config import SparkConfig, S3Config

logger = logging.getLogger(__name__)

class SparkSessionFactory:
    """
    Factory for creating and managing Spark Sessions.
    Handles dependencies (Delta, Kafka, S3A), configuration, and lifecycle.
    """
    
    _session: Optional[SparkSession] = None
    
    @classmethod
    def get_session(cls, config: SparkConfig = None) -> SparkSession:
        """
        Get existing session or create a new one based on configuration.
        """
        # Windows-specific Hack: Set HADOOP_HOME if missing to avoid immediate crash
        # Note: Real winutils.exe is still needed for full functionality, but this helps init.
        if os.name == 'nt':
            if 'HADOOP_HOME' not in os.environ:
                logger.warning("HADOOP_HOME not set. Setting temporary HADOOP_HOME to avoid immediate crash.")
                # Create a dummy hadoop/bin dir
                hadoop_dir = os.path.join(os.getcwd(), "hadoop")
                bin_dir = os.path.join(hadoop_dir, "bin")
                os.makedirs(bin_dir, exist_ok=True)
                os.environ['HADOOP_HOME'] = hadoop_dir
                # Add to PATH as well
                os.environ['PATH'] = os.environ['PATH'] + ";" + bin_dir
            if 'SPARK_LOCAL_IP' not in os.environ:
                os.environ['SPARK_LOCAL_IP'] = '127.0.0.1'
            if 'SPARK_LOCAL_HOSTNAME' not in os.environ:
                os.environ['SPARK_LOCAL_HOSTNAME'] = 'localhost'

        if cls._session and not cls._session.sparkContext._jsc.sc().isStopped():
            logger.info("Reusing existing Spark Session")
            return cls._session
            
        if config is None:
            # Fallback for dev/local testing without explicit config
            logger.warning("No Spark configuration provided. Using defaults.")
            config = SparkConfig()

        cls._session = cls._build_session(config)
        return cls._session

    @staticmethod
    def _build_session(config: SparkConfig) -> SparkSession:
        logger.info(f"Initializing Spark Session: {config.app_name} on {config.master}")
        
        # 1. Base Configuration
        spark_conf = SparkConf()
        spark_conf.setAppName(config.app_name)
        spark_conf.setMaster(config.master)
        
        # 2. Package Management dependencies
        packages = []
        user_packages = config.packages or []
        
        # Add user-defined packages first
        packages.extend(user_packages)

        # Helper to check if package is already included
        def has_package(keyword: str) -> bool:
            return any(keyword in p for p in packages)

        if config.enable_delta and not has_package("io.delta"):
            packages.append(config.maven_coordinates.get("delta", "io.delta:delta-spark_2.12:3.2.0"))
            
        if config.enable_kafka and not has_package("spark-sql-kafka"):
            packages.append(config.maven_coordinates.get("kafka", "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0"))
            
        if config.enable_s3a and not has_package("hadoop-aws"):
            # Need hadoop-aws for S3A filesystem support
            packages.append(config.maven_coordinates.get("aws_bundle", "org.apache.hadoop:hadoop-aws:3.3.4"))
            
        if not has_package("mysql"):
            packages.append(config.maven_coordinates.get("mysql", "com.mysql:mysql-connector-j:8.0.33"))
            
        if packages:
            # Deduplicate packages
            unique_packages = list(dict.fromkeys(packages))
            full_packages = ",".join(unique_packages)
            logger.info(f"Injecting Spark Packages: {full_packages}")
            spark_conf.set("spark.jars.packages", full_packages)
            
        # 3. Delta Lake Specific Handling
        if config.enable_delta:
            logger.info("Enabling Delta Lake Extensions")
            spark_conf.set("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
            spark_conf.set("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
            
        # 4. S3A Configuration Handling
        if config.enable_s3a and config.s3_config:
            s3 = config.s3_config
            logger.info(f"Configuring S3A endpoint: {s3.endpoint}")
            
            # Critical: fs.s3a.impl must match Hadoop version
            spark_conf.set("spark.hadoop.fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
            
            # Connection settings
            if s3.endpoint:
                spark_conf.set("spark.hadoop.fs.s3a.endpoint", s3.endpoint)
            
            spark_conf.set("spark.hadoop.fs.s3a.path.style.access", str(s3.path_style).lower())
            spark_conf.set("spark.hadoop.fs.s3a.connection.ssl.enabled", str(s3.ssl_enabled).lower())
            
            if s3.access_key and s3.secret_key:
                spark_conf.set("spark.hadoop.fs.s3a.access.key", s3.access_key)
                spark_conf.set("spark.hadoop.fs.s3a.secret.key", s3.secret_key)
                
            # Performance tuning for S3
            spark_conf.set("spark.hadoop.fs.s3a.fast.upload", "true")
            spark_conf.set("spark.hadoop.fs.s3a.committer.name", "directory") # Magic committer is usually better for HDFS/S3 but directory is safer broadly
            
        # 5. User additional overrides
        for key, value in config.extra_configs.items():
            spark_conf.set(key, value)
            
        # 6. Build the actual session
        builder = SparkSession.builder.config(conf=spark_conf)
        
        # Handle Hive support if needed (can be toggled via config later)
        # builder.enableHiveSupport() 
        
        session = builder.getOrCreate()
        logger.info(f"Spark Session Created: {session.version}")
        
        return session

    @classmethod
    def stop_session(cls):
        if cls._session:
            cls._session.stop()
            cls._session = None
            logger.info("Spark Session Stopped")
