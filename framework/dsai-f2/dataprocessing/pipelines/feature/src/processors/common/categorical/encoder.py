from pyspark.ml.feature import OneHotEncoder
from src.processors.base.feature_base_stage import FeatureBaseStage
from src.pipeline.feature_registry import FeatureRegistry

@FeatureRegistry.register("one_hot_encoder")
class OneHotProcessor(FeatureBaseStage):
    """
    Converts indexed categories into One-Hot Vectors.
    """
    def transform(self, df):
        input_col = self.params.get("column") # Should be the indexed column
        output_col = f"{input_col}_ohe"
        
        ohe = OneHotEncoder(inputCol=input_col, outputCol=output_col)
        # OHE in Spark is just a transformation (no fit needed usually, but good for consistency)
        model = ohe.fit(df)
        
        return model.transform(df)