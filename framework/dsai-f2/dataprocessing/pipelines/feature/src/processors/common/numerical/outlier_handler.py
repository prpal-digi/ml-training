from pyspark.sql import functions as F
from src.processors.base.feature_base_stage import FeatureBaseStage
from src.pipeline.feature_registry import FeatureRegistry
from src.utils.logger import Logger

@FeatureRegistry.register("outlier_handler")
class OutlierHandler(FeatureBaseStage):
    """
    Handles outliers by capping/flooring values using the IQR method.
    """
    def transform(self, df):
        col_name = self.params.get("column")
        # Get quantiles (25th and 75th percentile)
        quantiles = df.approxQuantile(col_name, [0.25, 0.75], 0.05)
        q1, q3 = quantiles[0], quantiles[1]
        iqr = q3 - q1
        
        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr
        
        Logger.info(f"Capping {col_name}: Bounds [{lower_bound}, {upper_bound}]")
        
        # Logic: If value < lower_bound, set to lower_bound; if > upper_bound, set to upper_bound
        return df.withColumn(
            col_name,
            F.when(F.col(col_name) < lower_bound, lower_bound)
             .when(F.col(col_name) > upper_bound, upper_bound)
             .otherwise(F.col(col_name))
        )