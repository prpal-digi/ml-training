import importlib
import os
from src.utils.logger import Logger
from src.utils.exceptions import ProcessorRegistrationError

class FeatureRegistry:
    """
    The Central Registry that maps YAML strings to Python Classes.
    Example: 'imputer' -> NumericalImputer class.
    """
    _registry = {}

    @classmethod
    def register(cls, name):
        """Decorator to register a new processor class."""
        def decorator(subclass):
            cls._registry[name] = subclass
            Logger.info(f"Registered Processor: {name}")
            return subclass
        return decorator

    @classmethod
    def get_processor(cls, name):
        """Retrieves a class from the registry by its YAML name."""
        if name not in cls._registry:
            # If not found, try to auto-discover by importing modules
            cls.discover_processors()
            
        if name not in cls._registry:
            Logger.error(f"Processor '{name}' not found in Registry.")
            raise ProcessorRegistrationError(f"No processor registered with name: {name}")
        
        return cls._registry[name]

    @classmethod
    def discover_processors(cls):
        """
        Scans the 'processors' folder and imports everything 
        to trigger the @register decorators.
        """
        Logger.info("Starting Auto-Discovery of Processors...")
        base_path = os.path.join("src", "processors")
        
        for root, _, files in os.walk(base_path):
            for file in files:
                if file.endswith(".py") and not file.startswith("__"):
                    # Convert file path to module path (e.g. src.processors.common.numerical.imputer)
                    module_path = os.path.join(root, file).replace(os.sep, ".").replace(".py", "")
                    try:
                        importlib.import_module(module_path)
                    except Exception as e:
                        Logger.warning(f"Could not import module {module_path}: {e}")