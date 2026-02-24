"""
Reads data from Relational Databases (RDBMS) via JDBC.
"""
from pyspark.sql import DataFrame
from ...base.base_stage import BaseStage
from ....pipeline.stage_registry import StageRegistry

@StageRegistry.register("jdbc_ingestion")
class JdbcIngestionStage(BaseStage):
    """
    Ingests data from databases using JDBC driver.
    Params:
        jdbc_config (dict): Connection details (url, user, password, dbtable, driver).
    """
    def execute(self, df: DataFrame = None) -> DataFrame:
        # Ingestion is usually the first stage, so df is often None
        jdbc_params = self.params.get("jdbc_config", {})
        
        self.logger.info(f"🔌 JDBC Ingestion: Reading table {jdbc_params.get('dbtable')}")
        
        return self.context.spark.read.format("jdbc") \
            .options(**jdbc_params).load()