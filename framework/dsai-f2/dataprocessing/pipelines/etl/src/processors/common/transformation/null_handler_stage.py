"""
Handles null values in a DataFrame based on job configuration.
"""

from pyspark.sql import DataFrame
from pyspark.sql.functions import col
from ...base.base_stage import BaseStage
from ....pipeline.stage_registry import StageRegistry


@StageRegistry.register("null_handler_stage")
class NullHandlerStage(BaseStage):

    def execute(self, df: DataFrame) -> DataFrame:
        if df is None:
            return None

        self.logger.info("Handling null values based on job configuration.")

        # Example: {"drop_cols": ["col1", "col2"], "fill_cols": {"col3": "value"}}
        drop_cols = self.params.get("drop_cols", [])
        fill_cols = self.params.get("fill_cols", {})

        # Drop specified columns
        for col_name in drop_cols:
            if col_name in df.columns:
                df = df.drop(col_name)

        # Fill null values in specified columns
        for col_name, fill_value in fill_cols.items():
            if col_name in df.columns:
                df = df.withColumn(col_name, col(col_name).fillna(fill_value))

        return df