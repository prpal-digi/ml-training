import argparse
import sys
from src.utils.logger import get_logger
from src.bootstrap.feature_context import FeatureContext
from src.pipeline.feature_executor import FeatureExecutor
from src.utils.spark_builder import SparkBuilder

logger = get_logger(__name__)

class FeatureLauncher:
    def __init__(self):
        self.parser = argparse.ArgumentParser(description="DSAI Feature Engineering Launcher")
        self._add_arguments()

    def _add_arguments(self):
        self.parser.add_argument("--job", required=True, help="Job name (e.g., customer_behavior_job)")
        self.parser.add_argument("--env", required=True, choices=["dev", "qa", "prod"], help="Environment")
        self.parser.add_argument("--date", required=False, help="Processing date (YYYY-MM-DD)")

    def run(self):
        args = self.parser.parse_args()
        logger.info(f"Launching Feature Job: {args.job} in {args.env} environment")

        try:
            # 1. Load Context & Configs
            # FeatureContext will load jobs/{args.job}.yaml and environments/{args.env}.yaml
            context = FeatureContext(job_name=args.job, env=args.env)
            
            # 2. Build Spark Session
            spark = SparkBuilder.get_session(context.get_config("spark_settings"))
            context.set_spark(spark)

            # 3. Read Input (Usually from Silver Layer)
            input_path = context.get_config("job.input_path")
            logger.info(f"Reading input data from: {input_path}")
            df = spark.read.format("delta").load(input_path)

            # 4. Initialize Executor and Run Pipeline
            # This is your Registry-based Executor that we discussed
            executor = FeatureExecutor(context)
            final_df = executor.run_pipeline(df)

            logger.info(f"Feature Job {args.job} completed successfully.")

        except Exception as e:
            logger.error(f"Critical Failure in Feature Launcher: {str(e)}")
            sys.exit(1)

if __name__ == "__main__":
    launcher = FeatureLauncher()
    launcher.run()