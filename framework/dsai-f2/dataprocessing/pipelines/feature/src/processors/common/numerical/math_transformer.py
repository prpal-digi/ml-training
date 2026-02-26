from pyspark.sql import functions as F
import numpy as np

@FeatureRegistry.register("math_transformer")
class MathTransformer(FeatureBaseStage):
    def transform(self, df):
        col = self.params.get("column")
        method = self.params.get("method", "log") # log, sqrt, abs
        
        if method == "log":
            return df.withColumn(f"{col}_log", F.log(F.col(col) + 1))
        elif method == "sqrt":
            return df.withColumn(f"{col}_sqrt", F.sqrt(F.col(col)))
        return df