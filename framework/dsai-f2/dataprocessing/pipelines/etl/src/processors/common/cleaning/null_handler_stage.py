from pyspark.sql import DataFrame
from ...base.base_stage import BaseStage
from ....pipeline.stage_registry import StageRegistry

@StageRegistry.register("null_handler")
class NullHandlerStage(BaseStage):

    """
    Handles missing values (NULLs) by replacing them with user-defined defaults.

    This stage is critical for ensuring that downstream mathematical operations 
    or joins do not fail due to unexpected null values. It uses Spark's `fillna` 
    under the hood for optimal performance.

    Configuration (YAML):
        mapping (dict): A dictionary where keys are column names and values 
                        are the desired default replacements.
                        Example: {"age": 0, "status": "Unknown"}
    """
    def execute(self, df: DataFrame) -> DataFrame:
        if df is None: return None
        
        null_mapping = self.params.get("mapping", {})
        if not null_mapping:
            self.logger.warning("No null mapping provided. Skipping NullHandlerStage.")
            return df

        self.logger.info(f"🧹 Filling NULLs for columns: {list(null_mapping.keys())}")
        return df.fillna(null_mapping)