from dataclasses import dataclass, field
from typing import Dict, List, Optional
import os


@dataclass
class S3Config:
    access_key: Optional[str] = None
    secret_key: Optional[str] = None
    endpoint: Optional[str] = None
    path_style: bool = True
    ssl_enabled: bool = False

    @classmethod
    def from_env(cls):
        """Load from environment variables if not provided."""
        return cls(
            access_key=os.getenv("AWS_ACCESS_KEY_ID"),
            secret_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
            endpoint=os.getenv("S3_ENDPOINT", "http://localhost:9000"),
            path_style=os.getenv("S3_PATH_STYLE_ACCESS", "true").lower() == "true",
            ssl_enabled=os.getenv("S3_SSL_ENABLED", "false").lower() == "true",
        )


@dataclass
class SparkConfig:
    app_name: str = "dsai-framework-app"
    master: str = "local[*]"
    enable_delta: bool = True
    enable_kafka: bool = True
    enable_s3a: bool = True
    packages: List[str] = field(default_factory=list)
    maven_coordinates: Dict[str, str] = field(
        default_factory=lambda: {
            "delta": "io.delta:delta-spark_2.12:3.1.0",
            "kafka": "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.0",
            "aws_bundle": "org.apache.hadoop:hadoop-aws:3.3.4",
        }
    )
    extra_configs: Dict[str, str] = field(default_factory=dict)

    # Optional S3 Configuration
    s3_config: Optional[S3Config] = None
