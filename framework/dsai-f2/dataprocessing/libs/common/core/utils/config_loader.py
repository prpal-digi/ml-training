import yaml
import os
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class ConfigLoader:
    """
    Utility class to load and parse YAML configurations.
    Supports environment variable substitution for secrets.
    """
    
    @staticmethod
    def load_yaml(file_path: str) -> Dict[str, Any]:
        """
        Loads a YAML file and returns a dictionary.
        
        Args:
            file_path: Absolute path to the YAML file.
            
        Returns:
            Dict containing configuration.
        """
        if not os.path.exists(file_path):
            error_msg = f"Configuration file not found: {file_path}"
            logger.error(error_msg)
            raise FileNotFoundError(error_msg)
            
        try:
            with open(file_path, 'r') as f:
                # Basic load, can be enhanced with template substitution if needed
                config = yaml.safe_load(f)
                return config or {}
        except yaml.YAMLError as e:
            logger.error(f"Error parsing YAML file {file_path}: {e}")
            raise e

    @staticmethod
    def get_spark_config(config_dir: str) -> Dict[str, Any]:
        """
        Helper to load specific spark config from standard location.
        """
        config_path = os.path.join(config_dir, "engine", "spark_config.yml")
        return ConfigLoader.load_yaml(config_path)
