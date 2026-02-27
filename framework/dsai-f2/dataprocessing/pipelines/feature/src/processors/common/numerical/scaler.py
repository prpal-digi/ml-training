import os
import pickle
from pyspark.ml.feature import MinMaxScaler, VectorAssembler
from src.processors.base.feature_base_stage import FeatureBaseStage
from src.pipeline.feature_registry import FeatureRegistry
from src.utils.logger import Logger

@FeatureRegistry.register("scaler")
class NumericalScaler(FeatureBaseStage):
    """
    Scales numerical features using MinMaxScaler and saves 
    parameters for Online Serving (.pkl).
    """
    def transform(self, df):
        input_col = self.params.get("column")
        output_col = f"{input_col}_scaled"
        
        # 1. Spark Scaler logic
        assembler = VectorAssembler(inputCols=[input_col], outputCol=f"{input_col}_vec")
        df_vec = assembler.transform(df)
        
        scaler = MinMaxScaler(inputCol=f"{input_col}_vec", outputCol=output_col)
        model = scaler.fit(df_vec)
        
        # 2. Extract Min/Max for Online (.pkl)
        # Spark's MinMaxScalerModel has 'originalMin' and 'originalMax'
        min_val = model.originalMin.toArray()[0]
        max_val = model.originalMax.toArray()[0]
        
        self.save_scaler_metadata(input_col, min_val, max_val)
        
        Logger.info(f"Scaler for {input_col}: Min={min_val}, Max={max_val} saved.")
        
        return model.transform(df_vec).drop(f"{input_col}_vec")

    def save_scaler_metadata(self, col_name, min_val, max_val):
        """
        Saves the min/max values to a pickle file so the Online API 
        can use the exact same scaling logic.
        """
        # Get path from YAML context or default
        artifacts_path = "artifacts/scalers/"
        os.makedirs(artifacts_path, exist_ok=True)
        
        metadata = {
            "column": col_name,
            "min": float(min_val),
            "max": float(max_val),
            "scaler_type": "MinMaxScaler"
        }
        
        file_path = f"{artifacts_path}{col_name}_scaler.pkl"
        with open(file_path, 'wb') as f:
            pickle.dump(metadata, f)
        
        Logger.info(f"Artifact saved: {file_path}")