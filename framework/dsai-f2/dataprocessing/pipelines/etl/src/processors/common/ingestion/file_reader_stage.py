from pyspark.sql import DataFrame
from ...base.base_stage import BaseStage
from ....pipeline.stage_registry import StageRegistry

@StageRegistry.register("bronze_reader")
class BronzeReaderStage(BaseStage):

    def execute(self, df: DataFrame = None) -> DataFrame:

        source_config = self.context.config.get("source", {})

        path = source_config.get("path")
        format_type = source_config.get("format", "parquet")

        if not path:
            raise ValueError("Source path not defined")
            
        conn_name = source_config.get("connection")
        if conn_name:
            conn = self.context.get_connection(conn_name)
            try:
                conn_config = conn.get_connection()
                if "base_path" in conn_config:
                    base_path = conn_config["base_path"]
                    import os
                    path = os.path.join(base_path, path).replace("\\", "/")
            except Exception as e:
                self.logger.warning(f"Could not fetch connection details for {conn_name}: {e}")

        self.logger.info(f"📂 Reading Bronze data from {path}")

        df = self.spark.read.format(format_type).load(path)

        self.logger.info(f"📊 Bronze rows read: {df.count()}")

        return df