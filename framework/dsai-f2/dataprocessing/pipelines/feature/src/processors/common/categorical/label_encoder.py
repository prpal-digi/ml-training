import pickle
import os
from pyspark.ml.feature import StringIndexer
from src.processors.base.feature_base_stage import FeatureBaseStage
from src.pipeline.feature_registry import FeatureRegistry
from src.utils.logger import Logger

@FeatureRegistry.register("label_encoder")
class LabelEncoder(FeatureBaseStage):
    """
    Encodes categories into numbers and saves the label mapping for Online Serving.
    """
    def transform(self, df):
        input_col = self.params.get("column")
        output_col = f"{input_col}_indexed"
        
        indexer = StringIndexer(inputCol=input_col, outputCol=output_col, handleInvalid="keep")
        model = indexer.fit(df)
        
        # Save mapping for Online API
        labels = model.labels
        self.save_mapping_artifact(input_col, labels)
        
        return model.transform(df)

    def save_mapping_artifact(self, col_name, labels):
        artifacts_path = "artifacts/encoders/"
        os.makedirs(artifacts_path, exist_ok=True)
        
        # Create a dictionary {Category: Index}
        mapping = {label: float(idx) for idx, label in enumerate(labels)}
        
        file_path = f"{artifacts_path}{col_name}_labels.pkl"
        with open(file_path, 'wb') as f:
            pickle.dump(mapping, f)
            
        Logger.info(f"Label Mapping saved: {file_path}")