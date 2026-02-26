from delta.tables import DeltaTable
from src.utils.logger import get_logger

logger = get_logger(__name__)

class DeltaOfflineSink:
    def __init__(self, table_path, partition_cols=None):
        self.table_path = table_path
        self.partition_cols = partition_cols

    def save(self, df):
        try:
            logger.info(f"Saving Gold Data to Delta path: {self.table_path}")
            
            # Check if table exists for MERGE, else do a simple write
            if DeltaTable.isDeltaTable(df.sparkSession, self.table_path):
                logger.info("Target table exists. Performing MERGE (Upsert)...")
                dt = DeltaTable.forPath(df.sparkSession, self.table_path)
                
                # Logic: Match on ID and Timestamp
                dt.alias("target").merge(
                    df.alias("updates"),
                    "target.entity_id = updates.entity_id AND target.event_timestamp = updates.event_timestamp"
                ).whenMatchedUpdateAll().whenNotMatchedInsertAll().execute()
            else:
                logger.info("Target table does not exist. Initializing Gold Table...")
                df.write.format("delta") \
                  .mode("overwrite") \
                  .partitionBy(self.partition_cols) \
                  .save(self.table_path)

            logger.info("Gold Data successfully saved to Offline Store.")

        except Exception as e:
            logger.error(f"Failed to save data to Delta Lake: {str(e)}")
            raise e