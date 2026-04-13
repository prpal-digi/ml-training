from pyspark.sql import DataFrame
from ...base.base_stage import BaseStage
from ....pipeline.stage_registry import StageRegistry

@StageRegistry.register("silver_writer")
class SilverWriterStage(BaseStage):
    """
    Persists the final, cleaned, and governed data into the Silver zone.
    
    The Silver zone represents the 'Source of Truth' for business users.
    Data is typically stored in optimized formats like Delta or Parquet.
    """
    def execute(self, df: DataFrame) -> DataFrame:
        if df is None: return None
        
        target_path = self.params.get("path")
        save_mode = self.params.get("save_mode", "overwrite")
        
        self.logger.info(f"🏆 Saving final data to Silver Zone at: {target_path}")
        df.write.mode(save_mode).parquet(target_path)
        return df