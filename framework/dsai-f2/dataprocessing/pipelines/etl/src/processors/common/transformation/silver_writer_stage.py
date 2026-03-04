""" Final write to Delta Lake (Silver Layer) """

from pyspark.sql import DataFrame
from pyspark.sql.functions import col
from ...base.base_stage import BaseStage
from ....pipeline.stage_registry import StageRegistry

@StageRegistry.register("silver_writer_stage")
class SilverWriterStage(BaseStage):
    
    def execute(self, df: DataFrame) -> DataFrame:
        if df is None:
            return None

        self.logger.info("Writing DataFrame to Delta Lake (Silver Layer).")

        # Example: {"path": "/path/to/silver/delta", "mode": "overwrite"}
        path = self.params.get("path")
        mode = self.params.get("mode", "overwrite")

        if not path:
            self.logger.error("❌ 'path' is mandatory for SilverWriterStage.")
            return df

        # Write to Delta Lake
        df.write.mode(mode).format("delta").save(path)

        return df