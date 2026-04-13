from pyspark.sql import DataFrame
from ...base.base_stage import BaseStage
from ....pipeline.stage_registry import StageRegistry

@StageRegistry.register("audit_columns")
class AuditColumnStage(BaseStage):
    """
    Adds technical metadata columns to the DataFrame for auditing purposes.
    
    Standard audit columns include processing timestamps and unique batch/job IDs.
    This is essential for identifying when a record was last updated or processed.
    """
    def execute(self, df: DataFrame) -> DataFrame:
        from pyspark.sql.functions import current_timestamp, lit
        if df is None: return None
        
        job_id = self.params.get("job_id", "manual_run")
        self.logger.info(f"Adding audit columns: load_timestamp and job_id ({job_id})")
        
        return df.withColumn("load_timestamp", current_timestamp()) \
                 .withColumn("job_id", lit(job_id))