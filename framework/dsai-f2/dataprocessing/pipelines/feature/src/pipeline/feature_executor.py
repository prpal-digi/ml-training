from src.utils.logger import get_logger
from src.assembly.feature_assembler import FeatureAssembler

logger = get_logger(__name__)

class FeatureExecutor:
    """
    Orchestrates the execution of Numerical, Categorical, and Text pipelines
    and assembles them into the final Gold Layer.
    """
    def __init__(self, config, numerical_pipeline, categorical_pipeline, text_pipeline):
        self.config = config
        self.num_pipe = numerical_pipeline
        self.cat_pipe = categorical_pipeline
        self.text_pipe = text_pipeline
        self.join_keys = config.get("join_keys", ["entity_id", "event_timestamp"])

    def execute(self, silver_df):
        try:
            logger.info("Starting Feature Execution Engine...")

            # 1. Run Individual Pipelines
            logger.info("Executing Numerical Pipeline...")
            num_df = self.num_pipe.transform(silver_df)

            logger.info("Executing Categorical Pipeline...")
            cat_df = self.cat_pipe.transform(silver_df)

            logger.info("Executing Text & TS Pipeline...")
            text_df = self.text_pipe.transform(silver_df)

            # 2. Assemble into Gold Feature Group
            assembler = FeatureAssembler(join_keys=self.join_keys)
            gold_df = assembler.assemble([num_df, cat_df, text_df])

            # 3. Final Validation before saving (Optional but recommended)
            # Yahan aap stats_validator call kar sakte hain
            
            logger.info(f"Gold Feature Group generated with {len(gold_df.columns)} features.")
            return gold_df

        except Exception as e:
            logger.error(f"Feature Execution failed: {str(e)}")
            raise e