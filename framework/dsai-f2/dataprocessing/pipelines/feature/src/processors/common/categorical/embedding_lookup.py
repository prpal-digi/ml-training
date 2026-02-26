from pyspark.sql import functions as F
from src.processors.base.feature_base_stage import FeatureBaseStage
from src.pipeline.feature_registry import FeatureRegistry
from src.utils.logger import Logger

@FeatureRegistry.register("embedding_lookup")
class EmbeddingLookup(FeatureBaseStage):
    """
    Joins existing embeddings (Word2Vec/Entity2Vec) to the main DataFrame.
    """
    def transform(self, df):
        id_col = self.params.get("id_column")
        embedding_path = self.params.get("embedding_source_path")
        
        Logger.info(f"Loading embeddings from {embedding_path}")
        
        # Load embedding table (assuming Delta/Parquet)
        emb_df = self.context.spark.read.load(embedding_path)
        
        # Join embeddings to main data
        return df.join(emb_df, on=id_col, how="left")