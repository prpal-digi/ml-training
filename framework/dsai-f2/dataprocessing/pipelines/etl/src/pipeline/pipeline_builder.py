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
    """
    Responsible for building the pipeline by instantiating stages
    based on YAML configuration.
    """

    def __init__(self, runtime_context, execution_tracker):
        self.runtime_context = runtime_context
        self.execution_tracker = execution_tracker
        self.config = runtime_context.config
        self.factory = StageFactory()

    def build(self) -> Tuple[PipelineExecutor, List]:
        """
        Build the pipeline by creating stage instances from the registry.
        """

        # 1️⃣ Create StageContext (shared with all stages)
        stage_context = StageContext(
            spark=self.runtime_context.spark,
            config=self.config,
            runtime_context=self.runtime_context
        )

        # 2️⃣ Fetch stages configuration
        stages_config = self.config.get("stages", [])

        # Fallback if stages are inside pipeline block
        if not stages_config and isinstance(self.config.get("pipeline"), dict):
            stages_config = self.config["pipeline"].get("stages", [])

        if not stages_config:
            logger.error("❌ No stages defined in the pipeline configuration!")
            raise ValueError("Pipeline configuration must contain a 'stages' list.")

        logger.info(f"🏗️ Building pipeline with {len(stages_config)} stages.")

        initialized_stages = []

        # 3️⃣ Iterate through stages defined in YAML
        for stage_entry in stages_config:

            # -----------------------------
            # Handle two YAML formats
            # -----------------------------

            # Format 1:
            # - bronze_reader
            if isinstance(stage_entry, str):
                stage_type = stage_entry
                inline_params = {}

            # Format 2:
            # - null_handler_stage:
            #       required_columns: [...]
            elif isinstance(stage_entry, dict):
                stage_type = list(stage_entry.keys())[0]
                inline_params = stage_entry[stage_type] or {}

            else:
                logger.error(f"❌ Invalid stage configuration: {stage_entry}")
                raise ValueError(f"Invalid stage configuration: {stage_entry}")

            logger.debug(f"Preparing stage: {stage_type}")
            logger.debug(f"Inline parameters: {inline_params}")

            try:
                # 4️⃣ Create stage instance via Factory
                stage_obj = self.factory.create_stage(
                    stage_type=stage_type,
                    stage_context=stage_context,
                    inline_params=inline_params
                )

                initialized_stages.append(stage_obj)

                logger.info(f"✅ Stage '{stage_type}' initialized successfully.")

            except Exception as e:
                logger.error(f"❌ Failed to initialize stage '{stage_type}': {str(e)}")
                raise

        # 5️⃣ Create executor
        executor = PipelineExecutor(
            runtime_context=self.runtime_context,
            execution_tracker=self.execution_tracker
        )

        logger.info("🚀 Pipeline successfully built and ready for execution.")

        return executor, initialized_stages