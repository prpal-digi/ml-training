import yaml
import os
from src.utils.logger import get_logger
from src.utils.exceptions import ConfigNotFoundError

logger = get_logger(__name__)

class FeatureConfigLoader:
    @staticmethod
    def load_yaml(file_path):
        """Standard YAML loader with Error Handling."""
        if not os.path.exists(file_path):
            logger.error(f"Config file not found: {file_path}")
            raise ConfigNotFoundError(f"Missing config: {file_path}")
        with open(file_path, 'r') as stream:
            try:
                return yaml.safe_load(stream) or {}
            except yaml.YAMLError as exc:
                logger.error(f"Error parsing YAML: {exc}")
                raise

    @staticmethod
    def _deep_merge(base, override):
        """Recursively merges two dicts so you don't lose base settings."""
        for key, value in override.items():
            if isinstance(value, dict) and key in base:
                base[key] = FeatureConfigLoader._deep_merge(base.get(key, {}), value)
            else:
                base[key] = value
        return base

    @classmethod
    def get_full_config(cls, job_name, env="dev"):
        """
        The Master Merger for Enterprise Standards:
        Base -> Environment -> Store -> Pipeline -> Job (Final Priority)
        """
        config_root = "config"
        
        # 1. Start with Base (Blueprint)
        master_config = cls.load_yaml(f"{config_root}/base_config.yaml")

        # 2. Layer Environment (Dev/Prod settings)
        env_cfg = cls.load_yaml(f"{config_root}/environments/{env}.yaml")
        master_config = cls._deep_merge(master_config, env_cfg)

        # 3. Layer Store Configs (Offline/Online Infrastructure)
        store_cfg = cls.load_yaml(f"{config_root}/store_configs/offline_store.yaml")
        master_config = cls._deep_merge(master_config, store_cfg)

        # 4. Layer Job Specific Logic
        job_cfg = cls.load_yaml(f"{config_root}/jobs/{job_name}.yaml")
        
        # 5. Check if job uses a specific pipeline template (e.g., daily_sync)
        pipe_name = job_cfg.get("pipeline_template", "daily_feature_sync")
        pipe_cfg = cls.load_yaml(f"{config_root}/pipelines/{pipe_name}.yaml")
        
        # Final priority: Pipeline settings, then Job specific overrides
        master_config = cls._deep_merge(master_config, pipe_cfg)
        master_config = cls._deep_merge(master_config, job_cfg)

        logger.info(f"Successfully assembled configuration for {job_name}")
        return master_config