import json
from src.utils.logger import get_logger
from src.pipeline.feature_registry import FeatureRegistry
from src.utils.redis_connector import RedisConnector  # Assuming you have this helper

logger = get_logger(__name__)

@FeatureRegistry.register("redis_online_sink")
class RedisOnlineSink:
    """
    Sinks the Gold Feature Group to Redis for real-time serving.
    Converts Spark Rows to JSON and stores them against the Entity ID.
    """
    def __init__(self, name, params, error_policy):
        self.name = name
        self.entity_key = params.get("entity_key", "entity_id")
        self.ttl = params.get("ttl", 86400)  # Default 24 hours
        self.key_prefix = params.get("key_prefix", "fg:gold")
        
        # Redis connection params from YAML
        self.redis_host = params.get("redis_host")
        self.redis_port = params.get("redis_port", 6379)
        self.redis_db = params.get("redis_db", 0)

    def execute(self, df):
        try:
            logger.info(f"Starting Online Sink to Redis: {self.name}")
            
            # 1. Convert DataFrame to JSON format per row
            # We use 'to_json' so FastAPI gets a ready-to-use dictionary
            json_df = df.select(
                self.entity_key, 
                F.to_json(F.struct([F.col(c) for c in df.columns])).alias("json_features")
            )

            # 2. Use mapPartitions for efficient Redis writing
            # This avoids creating a connection for every single row
            def push_to_redis(partition):
                # Create connection inside partition to reuse for multiple rows
                client = RedisConnector.get_client(
                    host=self.redis_host, 
                    port=self.redis_port, 
                    db=self.redis_db
                )
                
                pipeline = client.pipeline()  # Use Redis Pipeline for batching
                batch_count = 0
                
                for row in partition:
                    key = f"{self.key_prefix}:{row[self.entity_key]}"
                    value = row["json_features"]
                    
                    pipeline.setex(key, self.ttl, value)
                    batch_count += 1
                    
                    # Execute every 500 rows to avoid memory overflow in pipeline
                    if batch_count % 500 == 0:
                        pipeline.execute()
                
                pipeline.execute() # Final flush
                return [batch_count]

            # Execute the Spark action
            pushed_counts = json_df.rdd.mapPartitions(push_to_redis).collect()
            total_pushed = sum(pushed_counts)

            logger.info(f"Online Sink Successful. Pushed {total_pushed} features to Redis.")
            return df

        except Exception as e:
            logger.error(f"Failed to push data to Redis in stage {self.name}: {str(e)}")
            raise e