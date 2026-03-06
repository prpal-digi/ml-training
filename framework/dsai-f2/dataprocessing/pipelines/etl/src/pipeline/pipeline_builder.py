"""
Builder to construct the pipeline execution sequence using the StageRegistry.
"""
from typing import List, Tuple
from .stage_factory import StageFactory
from .pipeline_executor import PipelineExecutor
from ..processors.base.stage_context import StageContext 
from ..utils.logger import get_logger

logger = get_logger("PipelineBuilder")

class PipelineBuilder:
    def __init__(self, runtime_context, execution_tracker):
        self.runtime_context = runtime_context  # Job level context (Spark, JobID)
        self.execution_tracker = execution_tracker
        self.config = runtime_context.config
        self.factory = StageFactory()

    def build(self) -> Tuple[PipelineExecutor, List]:
        """
        Builds the pipeline by instantiating stages from the Registry.
        """
        # 1. Create StageContext for Processors
        # Yeh hamare processors ka "Oxygen" hai
        stage_context = StageContext(
            spark=self.runtime_context.spark,
            config=self.config,
            runtime_context=self.runtime_context
        )

        # 2. Get the ordered list of stages from YAML
        # Example: stages: ["jdbc_ingestion", "null_handler", "silver_writer"]
        stages_config = self.config.get("stages", [])
        
        # Fallback to pipeline block if stages is not at the root
        if not stages_config and isinstance(self.config.get("pipeline"), dict):
            stages_config = self.config["pipeline"].get("stages", [])
        
        if not stages_config:
            logger.error("❌ No stages defined in the pipeline configuration!")
            raise ValueError("Pipeline configuration must have a 'stages' list.")

        initialized_stages = []

        logger.info(f"🏗️ Building pipeline with {len(stages_config)} stages.")

        # 3. Loop through each stage defined in YAML
        for stage_entry in stages_config:
            # Handle both formats: "stage_name" or {"stage_name": {overrides}}
            stage_type = stage_entry if isinstance(stage_entry, str) else list(stage_entry.keys())[0]
            
            try:
                # Factory ab Registry se class uthayega
                stage_obj = self.factory.create_stage(
                    stage_type, 
                    stage_context
                )
                initialized_stages.append(stage_obj)
                logger.debug(f"✅ Stage '{stage_type}' linked successfully.")
            except Exception as e:
                logger.error(f"❌ Failed to link stage '{stage_type}': {str(e)}")
                raise

        # 4. Handover to Executor
        executor = PipelineExecutor(self.runtime_context, self.execution_tracker)
        
        return executor, initialized_stages