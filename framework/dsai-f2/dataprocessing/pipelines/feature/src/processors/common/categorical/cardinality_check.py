from src.processors.base.feature_base_stage import FeatureBaseStage
from src.pipeline.feature_registry import FeatureRegistry
from src.utils.logger import Logger

@FeatureRegistry.register("cardinality_check")
class CardinalityCheck(FeatureBaseStage):
    """
    Checks the number of unique values in a column to help decide encoding strategy.
    """
    def transform(self, df):
        col = self.params.get("column")
        threshold = self.params.get("threshold", 10)
        
        unique_count = df.select(col).distinct().count()
        Logger.info(f"Cardinality for {col}: {unique_count}")
        
        if unique_count > threshold:
            Logger.warning(f"High Cardinality detected in {col}. Recommend Hashing or Target Encoding.")
        
        return df