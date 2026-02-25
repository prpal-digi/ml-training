==========================================================================
DSAI-F2: UNIFIED ETL FRAMEWORK DOCUMENTATION
==========================================================================

1. OVERVIEW
-----------
DSAI-F2 is a metadata-driven Spark ETL framework designed for 
Bronze -> Silver -> Gold data processing. It follows the 
"Configuration over Code" principle, allowing pipelines to be 
built using YAML files without writing new Python code for 
standard transformations.

2. PROJECT STRUCTURE
--------------------
framework/dsai-f2/
├── dataprocessing/
│   └── pipelines/
│       └── embedding/              # Future Embedding Pipelines
│       └── etl/
│           ├── config/
│           │   ├── environments/   # env-specific configs
│           │   │   ├── dev.yaml
│           │   │   ├── qa.yaml
│           │   │   └── prod.yaml
│           │   ├── jobs/base/      # Job definitions
│           │   │   ├── base_bronze_job.yaml
│           │   │   └── base_silver_job.yaml
│           │   ├── pipelines/     # Pipeline flow definitions
│           │   │   ├── bronze_ingestion_pipeline.yaml
│           │   │   ├── enriched_silver_pipeline.yaml
│           │   │   ├── security_compliance_pipeline.yaml
│           │   │   ├── semi_structured_silver_pipeline.yaml
│           │   │   ├── structured_silver_pipeline.yaml
│           │   │   └── unstructured_pipeline.yaml
│           │   ├── sources/        # Source connection details
│           │   │   ├── filesystem/
│           │   │   │   └── base_filesystem_source.yaml
│           │   │   ├── streaming/
│           │   │   │   └── base_kafka_source.yaml
│           │   │   └── structured/
│           │   │       └── base_jdbc_source.yaml
│           │   ├── base_config.yaml
│           │   └── README.md
│           │
│           ├── src/
│           │   ├── bootstrap/      # App Initialization
│           │   │   ├── __init__.py
│           │   │   ├── config_loader.py
│           │   │   └── runtime_context.py
│           │   ├── orchestration/  # Job Monitoring
│           │   │   ├── __init__.py
│           │   │   ├── execution_tracker.py
│           │   │   ├── metadata_store.py
│           │   │   └── retry_handler.py
│           │   ├── pipeline/       # Core Engine
│           │   │   ├── __init__.py
│           │   │   ├── pipeline_builder.py
│           │   │   ├── pipeline_executor.py
│           │   │   ├── stage_factory.py
│           │   │   └── stage_registry.py
│           │   ├── processors/         # THE WORKER BEES
│           │   │   ├── __init__.py
│           │   │   ├── base/
│           │   │   │   ├── base_stage.py
│           │   │   │   └── stage_context.py
│           │   │   ├── common/
│           │   │   │   ├── __init__.py
│           │   │   │   ├── ingestion/
│           │   │   │   │   ├── jdbc_ingestion_stage.py
│           │   │   │   │   ├── s3_ingestion_stage.py
│           │   │   │   │   ├── kafka_ingestion_stage.py
│           │   │   │   │   └── bronze_writer_stage.py
│           │   │   │   ├── cleaning/
│           │   │   │   │   ├── null_handler_stage.py
│           │   │   │   │   ├── duplicate_removal_stage.py
│           │   │   │   │   ├── trim_columns_stage.py
│           │   │   │   │   └── data_standardization_stage.py
│           │   │   │   ├── validation/
│           │   │   │   │   ├── schema_validation_stage.py
│           │   │   │   │   ├── data_type_validation_stage.py
│           │   │   │   │   ├── range_validation_stage.py
│           │   │   │   │   └── mandatory_field_validation_stage.py
│           │   │   │   ├── transformation/
│           │   │   │   │   ├── column_rename_stage.py
│           │   │   │   │   ├── derived_column_stage.py
│           │   │   │   │   ├── json_flatten_stage.py
│           │   │   │   │   ├── explode_array_stage.py
│           │   │   │   │   └── type_cast_stage.py
│           │   │   │   ├── enrichment/
│           │   │   │   │   ├── join_dimension_stage.py
│           │   │   │   │   ├── lookup_enrichment_stage.py
│           │   │   │   │   └── external_api_enrichment_stage.py
│           │   │   │   ├── security/
│           │   │   │   │   ├── pii_masking_stage.py
│           │   │   │   │   ├── encryption_stage.py
│           │   │   │   │   └── column_level_security_stage.py
│           │   │   │   └── governance/
│           │   │   │       ├── audit_column_stage.py
│           │   │   │       ├── lineage_tracking_stage.py
│           │   │   │       ├── quality_metrics_stage.py
│           │   │   │       └── silver_writer_stage.py
│           │   │   └── custom/
│           │   │       ├── __init__.py
│           │   │       └── (Add Job Specific Stages Here)
│           │   ├── utils/          # Shared Helpers
│           │   │   ├── __init__.py
│           │   │   ├── constants.py
│           │   │   ├── delta_utils.py
│           │   │   ├── exceptions.py
│           │   │   ├── logger.py
│           │   │   └── spark_builder.py
│           │   ├── __init__.py
│           │   └── etl_launcher.py  # Main Entry Point
│           │
│           ├── Dockerfile
│           ├── entrypoint.sh
│           ├── main.py              # Wrapper for launcher
│           ├── pyproject.toml
│           └── README.md

3. EXECUTION FLOW (STEP-BY-STEP)
--------------------------------
STEP 1: Trigger
- Command: python src/etl_launcher.py --env dev --job order_silver_job

STEP 2: Config Loading (ConfigLoader)
- Loads 'order_silver_job.yaml'.
- Merges it with 'base_config.yaml', 'dev.yaml', and linked Source/Pipeline files.
- Generates a final consolidated configuration dictionary.

STEP 3: Processor Discovery (StageRegistry)
- Launcher scans 'src/processors/' directory.
- All classes with '@StageRegistry.register' are mapped to their aliases.

STEP 4: Pipeline Building (PipelineBuilder)
- Reads 'stages' list from YAML (e.g., null_handler, pii_masking).
- Factory creates Python objects for each stage with specific parameters.

STEP 5: Execution (PipelineExecutor)
- Executes stages sequentially.
- Passes Spark DataFrame from one stage to the next.
- Writes final output to Delta Lake (Silver Layer).

4. FILE DESCRIPTIONS & USAGE
----------------------------
- etl_launcher.py: Entry point; handles CLI and starts the engine.
- config_loader.py: Merges all YAMLs into a single runtime config.
- stage_factory.py: Converts YAML strings into live Python Stage objects.
- pipeline_executor.py: Manages the execution loop and DataFrame handover.
- retry_handler.py: Handles transient failures with backoff logic.
- logger.py: Standardized logging (Logs Row Counts, Time, and Status).

5. CONFIGURATION GUIDE
----------------------
- To add a New Source: Create file in 'config/sources/' with connection details.
- To add a New Pipeline: Create file in 'config/pipelines/' with stage list.
- To add a New Job: Create file in 'config/jobs/' linking Source + Pipeline.
- To change Environment: Modify files in 'config/environments/' (S3 paths, URLs).

6. ERROR HANDLING & BATCHING
----------------------------
- RETRY LOGIC: If a stage fails (e.g. S3 Timeout), it retries 'n' times 
  defined in 'base_config.yaml'.
- DEAD LETTER QUEUE (DLQ): Records failing validation can be routed to an 
  'error_table' while the rest of the job continues.
- BATCHING: Spark handles data in partitions. For 10,000 records, Spark 
  divides them into parallel tasks. If a task fails, Spark's lineage 
  recomputes only the failed part.
- FALLBACK: If max retries are exhausted, the job marks status as 'FAILED' 
  in the Metadata Store and stops execution to prevent data corruption.

7. HOW TO ADD CUSTOM LOGIC
--------------------------
1. Create a new .py file in 'src/processors/custom/'.
2. Inherit from 'BaseStage'.
3. Use '@StageRegistry.register("your_name")' decorator.
4. Import the file in 'src/processors/custom/__init__.py'.

==========================================================================
DOCUMENT END
==========================================================================