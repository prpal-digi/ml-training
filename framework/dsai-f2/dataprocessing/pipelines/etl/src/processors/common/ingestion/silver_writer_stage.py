from pyspark.sql import DataFrame
from ...base.base_stage import BaseStage
from ....pipeline.stage_registry import StageRegistry

@StageRegistry.register("silver_writer")
class SilverWriterStage(BaseStage):

    def execute(self, df: DataFrame):

        target_config = self.context.config.get("target", {})

        path = target_config.get("path")
        format_type = target_config.get("format", "parquet")
        save_mode = target_config.get("write_options", {}).get("mode", "overwrite")
        
        conn_name = target_config.get("connection")
        if conn_name:
            conn = self.context.get_connection(conn_name)
            try:
                conn_config = conn.get_connection()
                if "base_path" in conn_config:
                    base_path = conn_config["base_path"]
                    import os
                    path = os.path.join(base_path, path).replace("\\", "/")
            except Exception as e:
                self.logger.warning(f"Could not fetch connection details for {conn_name}: {e}")

        self.logger.info(f"💾 Writing Silver data to {path}")
        
        # 3. Post-processing Validation: Final Row Count
        final_count = df.count()
        self.logger.info(f"📈 Post-processing Validation: Final row count before writing: {final_count}")

        df.write.mode(save_mode).format(format_type).save(path)

        self.logger.info("✅ Silver write completed.")
        
        # Read back written files to verify and log a sample
        try:
            self.logger.info(f"🔍 Reading back from Silver layer path: {path} to verify.")
            verification_df = self.spark.read.format(format_type).load(path)
            self.logger.info("📄 Sample of written records (limit 5):")
            verification_df.show(5, truncate=False)
        except Exception as e:
            self.logger.error(f"❌ Failed to read written Silver data for verification: {str(e)}")

        return df