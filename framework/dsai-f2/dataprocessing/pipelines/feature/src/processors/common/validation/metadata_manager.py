from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, LongType, TimestampType
import datetime
import json

class MetadataManager:
    def __init__(self, job_id, metadata_table_path):
        self.job_id = job_id
        self.metadata_table_path = metadata_table_path

    def log_metadata(self, df, stage_name):
        # 1. Capture schema as a JSON string
        schema_json = json.dumps(df.schema.jsonValue())
        
        # 2. Get basic stats
        row_count = df.count()
        column_count = len(df.columns)
        
        # 3. Create a single-row DataFrame for metadata
        spark = df.sparkSession
        metadata_row = [(
            self.job_id,
            stage_name,
            row_count,
            column_count,
            schema_json,
            datetime.datetime.now()
        )]
        
        schema = StructType([
            StructField("job_id", StringType(), False),
            StructField("stage_name", StringType(), False),
            StructField("row_count", LongType(), False),
            StructField("column_count", LongType(), False),
            StructField("schema_json", StringType(), False),
            StructField("log_timestamp", TimestampType(), False)
        ])
        
        metadata_df = spark.createDataFrame(metadata_row, schema)

        # 4. Save to Delta Table (Append mode taaki history bani rahe)
        # Isse aap lineage track kar sakte hain
        metadata_df.write.format("delta") \
            .mode("append") \
            .save(self.metadata_table_path)

        print(f"Successfully logged metadata for {stage_name} to {self.metadata_table_path}")