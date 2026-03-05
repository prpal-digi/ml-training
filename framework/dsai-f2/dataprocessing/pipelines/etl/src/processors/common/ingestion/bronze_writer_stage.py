"""
Persists raw data into the Bronze (Landing) layer.
"""
from pyspark.sql import DataFrame
from ...base.base_stage import BaseStage
from ....pipeline.stage_registry import StageRegistry

@StageRegistry.register("bronze_writer")
class BronzeWriterStage(BaseStage):
    """
    Writes the current DataFrame to the Bronze zone as-is.
    Params:
        path (str): Target directory in the data lake.
        save_mode (str): 'append' or 'overwrite'. Default: 'append'.
    """
    def execute(self, df: DataFrame) -> DataFrame:
        if df is None:
            self.logger.error("❌ No data to write to Bronze.")
            return None
            
        target_config = self.context.config.get("target", {})
        
        path = target_config.get("path") or self.params.get("path")
        
        if not path:
            raise ValueError("BronzeWriterStage requires 'path' configuration")
        
        save_mode = target_config.get("write_options", {}).get("mode") or self.params.get("save_mode", "append")
        
        # Prepend base directory for the target if defined in connection, currently assuming path is relative to bucket
        # Alternatively, we just use the raw connection details if needed but for delta/parquet write we can just pass the path.
        # Actually wait, let's get connection details to see if we need a full URI
        conn_name = target_config.get("connection") or self.params.get("connection")
        if conn_name:
            conn = self.context.get_connection(conn_name)
            # Assuming conn.get_connection() gives some base path or S3 details
            # Local connection returns a config object usually, wait let's just use the path assuming standard mount or local path for now.
            try:
                conn_config = conn.get_connection()
                if "base_path" in conn_config:
                    base_path = conn_config["base_path"]
                    # handle windows paths if necessary, assuming /
                    import os
                    path = os.path.join(base_path, path).replace("\\", "/")
            except Exception as e:
                self.logger.warning(f"Could not fetch connection details for {conn_name}: {e}")
        
        self.logger.info(f"💾 Bronze Writer: Saving raw data to {path}")
        
        format_type = target_config.get("format", "parquet")
        
        # Saving as the target format
        df.write.mode(save_mode).format(format_type).save(path)
        
        # Return df so the pipeline can continue to Cleaning/Transformation
        return df