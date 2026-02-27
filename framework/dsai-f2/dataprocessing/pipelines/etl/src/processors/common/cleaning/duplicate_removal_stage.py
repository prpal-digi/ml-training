from pyspark.sql import DataFrame
from ...base.base_stage import BaseStage
from ....pipeline.stage_registry import StageRegistry

@StageRegistry.register("duplicate_removal")
class DuplicateRemovalStage(BaseStage):
    """
    Removes redundant or identical records from the dataset.

    This stage ensures data uniqueness. It can be configured to look for 
    duplicates across the entire row or only within a specific subset of 
    columns (e.g., Primary Keys).

    Configuration (YAML):
        subset (list, optional): List of column names to consider for identifying 
                                 duplicates. If omitted, the stage checks all columns.
                                 Example: ["transaction_id", "user_id"]
    """
    def execute(self, df: DataFrame) -> DataFrame:
        if df is None: return None
        
        subset = self.params.get("subset")
        if subset:
            self.logger.info(f"🚫 Removing duplicates based on subset: {subset}")
            return df.dropDuplicates(subset)
        
        self.logger.info("🚫 Removing exact row duplicates across all columns.")
        return df.dropDuplicates()