from pyspark.sql import functions as F
from src.processors.base.feature_base_stage import FeatureBaseStage
from src.pipeline.feature_registry import FeatureRegistry
from src.utils.feature_utils import FeatureUtils

@FeatureRegistry.register("window_aggregator")
class WindowAggregator(FeatureBaseStage):
    """
    Calculates rolling aggregates (Mean, Sum, etc.) over a time window.
    """
    def transform(self, df):
        partition_col = self.params.get("partition_by", "sku_id")
        order_col = self.params.get("order_by", "event_timestamp")
        target_col = self.params.get("column")
        window_days = self.params.get("window_days", 7)
        
        # Convert days to seconds for Spark Range Window
        window_seconds = window_days * 86400 
        
        # Using our utility helper
        spec = FeatureUtils.get_window_spec(partition_col, order_col, window_seconds)
        
        output_col = f"avg_{target_col}_last_{window_days}d"
        return df.withColumn(output_col, F.avg(target_col).over(spec))