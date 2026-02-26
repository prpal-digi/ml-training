from functools import reduce
from pyspark.sql import DataFrame
from src.utils.logger import get_logger

# Professional Logger Initialization
logger = get_logger(__name__)

class FeatureAssembler:
    """
    THE JOINER: This class merges multiple feature dataframes 
    (Numerical, Categorical, Text) into a single unified Gold Table.
    """
    def __init__(self, join_keys, join_type="inner"):
        """
        :param join_keys: List of columns to join on (e.g., ['customer_id', 'event_timestamp'])
        :param join_type: Spark join type (default: inner)
        """
        self.join_keys = join_keys
        self.join_type = join_type

    def assemble(self, feature_dfs: list) -> DataFrame:
        """
        Merges a list of DataFrames based on the provided join keys.
        """
        if not feature_dfs:
            logger.error("Empty list of DataFrames passed to FeatureAssembler.")
            raise ValueError("No DataFrames provided for assembly.")

        logger.info(f"Starting feature assembly for {len(feature_dfs)} dataframes using keys: {self.join_keys}")

        try:
            # Using reduce to join all dataframes in the list one by one
            assembled_df = reduce(
                lambda df1, df2: df1.join(df2, on=self.join_keys, how=self.join_type), 
                feature_dfs
            )

            final_cols = len(assembled_df.columns)
            final_rows = assembled_df.count()
            
            logger.info(f"Assembly completed successfully. Final Shape: {final_rows} rows x {final_cols} columns.")
            
            return assembled_df

        except Exception as e:
            logger.error(f"Error during feature assembly: {str(e)}")
            raise e