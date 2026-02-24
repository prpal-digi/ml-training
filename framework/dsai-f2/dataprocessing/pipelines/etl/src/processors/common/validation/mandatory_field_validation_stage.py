from pyspark.sql import DataFrame
from ...base.base_stage import BaseStage
from ....pipeline.stage_registry import StageRegistry

@StageRegistry.register("mandatory_field_validation")
class MandatoryFieldValidationStage(BaseStage):
    """
    Ensures that critical business columns do not contain NULL values.
    
    If a mandatory column (like 'order_id') is NULL, the data is unusable.
    This stage validates data integrity at the row level.

    Configuration (YAML):
        mandatory_columns (list): Columns that cannot be NULL.
        action (str): "fail" or "warn". Defaults to "fail".
    """
    def execute(self, df: DataFrame) -> DataFrame:
        if df is None: return None
        
        mandatory_cols = self.params.get("mandatory_columns", [])
        action = self.params.get("action", "fail")
        
        for c in mandatory_cols:
            null_count = df.filter(df[c].isNull()).count()
            if null_count > 0:
                msg = f"❌ Mandatory column '{c}' has {null_count} NULL records!"
                if action == "fail":
                    self.logger.error(msg)
                    raise ValueError(msg)
                else:
                    self.logger.warning(msg)
                    
        return df