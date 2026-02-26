from pyspark.sql import functions as F
from src.processors.base.feature_base_stage import FeatureBaseStage
from src.pipeline.feature_registry import FeatureRegistry
from src.utils.logger import Logger

@FeatureRegistry.register("interaction_processor")
class InteractionProcessor(FeatureBaseStage):
    """
    Creates interaction features by combining two or more columns.
    Example: col_a * col_b
    """
    def transform(self, df):
        col_a = self.params.get("column_a")
        col_b = self.params.get("column_b")
        operation = self.params.get("operation", "multiply") # multiply, add, divide
        output_col = self.params.get("output_column", f"{col_a}_{operation}_{col_b}")

        Logger.info(f"Creating interaction: {col_a} {operation} {col_b}")

        if operation == "multiply":
            return df.withColumn(output_col, F.col(col_a) * F.col(col_b))
        elif operation == "add":
            return df.withColumn(output_col, F.col(col_a) + F.col(col_b))
        elif operation == "divide":
            # Adding a small epsilon to avoid DivisionByZero error
            return df.withColumn(output_col, F.col(col_a) / (F.col(col_b) + 0.0001))
        
        return df