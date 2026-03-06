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
        
        initial_count = df.count()
        subset = self.params.get("subset", df.columns)
        
        # Identify rows with nulls in the subset
        # Construct a condition: col1 isNull OR col2 isNull ...
        from pyspark.sql.functions import col
        null_condition = getattr(col(subset[0]), "isNull")()
        for c in subset[1:]:
            null_condition = null_condition | getattr(col(c), "isNull")()
            
        null_df = df.filter(null_condition)
        null_count = null_df.count()
        
        if null_count > 0:
            self.logger.warning(f"🧹 Found {null_count} records containing NULL values before removal. Showing sample:")
            null_df.show(5, truncate=False)
        else:
            self.logger.info("🧹 No NULL records found in the specified subset.")
            
        clean_df = df.dropna(subset=subset)
        final_count = clean_df.count()
        
        self.logger.info(f"🧹 Null Handling complete. Removed: {initial_count - final_count} records. Remaining: {final_count} records.")
        return clean_df