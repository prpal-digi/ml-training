"""
ETL Framework Launcher
----------------------
Purpose: Entry point to trigger Spark jobs using dynamic configurations.
Usage: python etl_launcher.py --env dev --job client_a/orders_silver_job
"""

import argparse
import sys
import importlib
import os
import traceback

from .bootstrap.config_loader import ConfigLoader
from .utils.spark_builder import SparkBuilder
from .bootstrap.runtime_context import RuntimeContext
from .orchestration.execution_tracker import ExecutionTracker
from .orchestration.metadata_store import MetadataStore
from .pipeline.pipeline_builder import PipelineBuilder
from .utils.logger import get_logger

# Initialize Logger
logger = get_logger("ETL_Launcher")

def load_processors():
    """
    Dynamically discovers and imports all processors (Generic & Custom).
    This ensures all Stage classes are registered in the StageRegistry
    before the PipelineBuilder starts.
    """
    # Root path of the processors directory
    base_path = os.path.dirname(__file__)
    processors_path = os.path.join(base_path, "processors")
    
    logger.info("Discovering and registering processors...")
    
    # Walk through all subdirectories (common, custom, etc.)
    for root, _, files in os.walk(processors_path):
        for file in files:
            if file.endswith(".py") and not file.startswith("__"):
                # Convert file system path to python module path
                rel_path = os.path.relpath(os.path.join(root, file), base_path)
                module_name = "etl.src." + rel_path.replace(os.path.sep, ".").replace(".py", "")
                
                try:
                    importlib.import_module(module_name)
                    logger.debug(f"Successfully registered: {module_name}")
                except Exception as e:
                    logger.error(f"Failed to register processor {module_name}: {str(e)}")

def main():
    # 1. Parse Command Line Arguments
    parser = argparse.ArgumentParser(description="Spark ETL Framework Launcher")
    
    parser.add_argument("--env", 
                        required=True, 
                        choices=['dev', 'qa', 'prod'], 
                        help="Target environment (dev, qa, or prod)")
    
    parser.add_argument("--job", 
                        required=True, 
                        dest="job_path",
                        help="Relative path to the job YAML file (e.g., 'ecommerce/order_job')")

    args = parser.parse_args()
    
    # Normalize job key (strip extension if provided by mistake)
    job_key = args.job_path.replace(".yaml", "").replace(".yml", "")
    
    logger.info("="*60)
    logger.info(f"STARTING JOB: {job_key} | ENV: {args.env.upper()}")
    logger.info("="*60)

    try:
        # 2. Dynamic Registration
        # Loads all processors so they register themselves with the framework
        load_processors()

        # 3. Build Full Configuration
        # Merges Base + Env + Source + Pipeline + Job (with Overrides)
        logger.info("Loading and merging configurations...")
        config_loader = ConfigLoader() 
        full_config = config_loader.load_config(args.env, job_key)

        # 4. Initialize Spark Session
        # Configured based on the merged environment and job requirements
        logger.info("Initializing Spark Session...")
        spark = SparkBuilder.build(full_config)

        # 5. Create Runtime Context
        # Container for SparkSession and Configuration to pass through stages
        runtime_context = RuntimeContext(spark, full_config)

        # 6. Initialize Execution Tracking & Metadata
        # Tracks start/end times and job status in the MetadataStore
        metadata_store = MetadataStore()
        execution_tracker = ExecutionTracker(metadata_store)
        execution_tracker.start_job(job_key)

        # 7. Construct the Pipeline
        # PipelineBuilder handles the StageRegistry and applies 'stage_overrides'
        logger.info(f"Building pipeline for pattern: {full_config.get('pipeline_name')}")
        builder = PipelineBuilder(runtime_context, execution_tracker)
        executor, stages = builder.build()

        # 8. Execute Pipeline Stages
        # Orchestrator loops through the stages and passes the DataFrame
        logger.info(f"Executing {len(stages)} stages...")
        executor.execute(stages)

        # 9. Finalize
        execution_tracker.end_job("SUCCESS")
        logger.info("Job Completed Successfully.")

    except Exception as e:
        logger.error("Job Failed with Error: {str(e)}")
        logger.error(traceback.format_exc()) # Log the full stack trace for debugging
        
        if 'execution_tracker' in locals():
            execution_tracker.end_job("FAILED", error=str(e))
        
        sys.exit(1)

if __name__ == "__main__":
    main()