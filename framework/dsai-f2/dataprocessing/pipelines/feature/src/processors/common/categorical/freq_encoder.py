import pickle
import os
from pyspark.sql import functions as F
from src.processors.base.feature_base_stage import FeatureBaseStage
from src.pipeline.feature_registry import FeatureRegistry
from src.utils.logger import Logger

@FeatureRegistry.register("frequency_encoder")
class FrequencyEncoder(FeatureBaseStage):
    """
    Replaces categories with their frequency or count percentage.
    """
    def transform(self, df):
        col = self.params.get("column")
        output_col = f"{col}_freq"
        
        # Calculate frequencies
        total_count = df.count()
        counts_df = df.groupBy(col).count()
        counts_df = counts_df.withColumn(output_col, F.col("count") / total_count)
        
        # Save frequencies for Online Serving
        freq_map = {row[col]: row[output_col] for row in counts_df.collect()}
        self.save_freq_artifact(col, freq_map)
        
        # Join back to original DF
        return df.join(counts_df.select(col, output_col), on=col, how="left")

    def save_freq_artifact(self, col_name, freq_map):
        artifacts_path = "artifacts/encoders/"
        os.makedirs(artifacts_path, exist_ok=True)
        
        file_path = f"{artifacts_path}{col_name}_freq.pkl"
        with open(file_path, 'wb') as f:
            pickle.dump(freq_map, f)
        Logger.info(f"Frequency Map saved for {col_name}")