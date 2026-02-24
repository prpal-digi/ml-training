"""
Persists raw data into the Bronze (Landing) layer.
"""
from pyspark.sql import DataFrame
from ...base.base_stage import BaseStage
from ....pipeline.stage_registry import StageRegistry

@StageRegistry.register("bronze_writer")
class BronzeWriterStage(BaseStage):
    """
    Writes the current DataFrame to the Bronze zone as-is.
    Params:
        path (str): Target directory in the data lake.
        save_mode (str): 'append' or 'overwrite'. Default: 'append'.
    """
    def execute(self, df: DataFrame) -> DataFrame:
        if df is None:
            self.logger.error("❌ No data to write to Bronze.")
            return None
            
        path = self.params.get("path")
        save_mode = self.params.get("save_mode", "append")
        
        self.logger.info(f"💾 Bronze Writer: Saving raw data to {path}")
        
        # Saving as Parquet for performance and compression
        df.write.mode(save_mode).parquet(path)
        
        # Return df so the pipeline can continue to Cleaning/Transformation
        return df