from pyspark.ml.feature import Bucketizer
from src.processors.base.feature_base_stage import FeatureBaseStage
from src.pipeline.feature_registry import FeatureRegistry
from src.utils.logger import Logger

@FeatureRegistry.register("binner")
class NumericalBinner(FeatureBaseStage):
    """
    Discretizes continuous features into buckets (bins).
    """
    def transform(self, df):
        input_col = self.params.get("column")
        output_col = f"{input_col}_binned"
        # Splits should be a list of numbers like [0, 10, 20, 100]
        splits = self.params.get("splits") 

        if not splits:
            Logger.error("Binner requires 'splits' parameter in YAML.")
            return df

        Logger.info(f"Binning column {input_col} into {len(splits)-1} buckets.")

        try:
            bucketizer = Bucketizer(
                splits=splits, 
                inputCol=input_col, 
                outputCol=output_col,
                handleInvalid="keep" # Keeps nulls/outliers in a separate bucket
            )
            return bucketizer.transform(df)
        except Exception as e:
            Logger.error(f"Binning failed: {str(e)}")
            raise e