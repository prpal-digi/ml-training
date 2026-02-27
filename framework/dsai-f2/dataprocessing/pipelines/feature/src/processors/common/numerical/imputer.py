from pyspark.ml.feature import Imputer
from src.processors.base.feature_base_stage import FeatureBaseStage
from src.pipeline.feature_registry import FeatureRegistry
from src.utils.logger import Logger

# 1. ENTRY IN REGISTRY: This tells the framework that "numerical_imputer" 
# in YAML maps to this class.
@FeatureRegistry.register("numerical_imputer")
class NumericalImputer(FeatureBaseStage):
    """
    Processor to handle missing numerical values using Mean, Median, or Mode.
    """

    def transform(self, df):
        """
        Implements the actual Spark Imputation logic.
        """
        # Get parameters from YAML (via self.params from Base class)
        input_cols = self.params.get("input_cols")
        strategy = self.params.get("strategy", "median") # Default to median
        output_cols = [f"{c}_imputed" for c in input_cols]

        Logger.info(f"Imputing columns {input_cols} using {strategy} strategy.")

        try:
            # Initialize Spark's Imputer
            imputer = Imputer(
                inputCols=input_cols, 
                outputCols=output_cols, 
                strategy=strategy
            )

            # Fit and Transform
            model = imputer.fit(df)
            return model.transform(df)

        except Exception as e:
            Logger.error(f"Failed during Imputation: {str(e)}")
            # This error will be caught by @RetryHandler in the Base class!
            raise e