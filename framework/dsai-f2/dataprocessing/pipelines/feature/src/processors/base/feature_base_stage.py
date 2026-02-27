from abc import ABC, abstractmethod
from src.utils.logger import Logger
from src.orchestration.retry_handler import RetryHandler

class FeatureBaseStage(ABC):
    """
    Base class for all feature engineering stages.
    Provides the standard execution flow and Retry logic.
    """
    def __init__(self, name, params, error_policy=None):
        self.name = name
        self.params = params
        # Default policy if not provided in YAML
        self.error_policy = error_policy or {
            "max_retries": 3, 
            "backoff": 2, 
            "action": "stop_job"
        }

    @abstractmethod
    def transform(self, df):
        """
        This method must be implemented by every child class (Imputer, Scaler etc.)
        """
        pass

    # YAHAN HUM RETRY LOGIC APPLY KAR RAHE HAIN
    @RetryHandler.with_retry() 
    def execute(self, df):
        """
        Standard execution wrapper that the Executor calls.
        It uses the @with_retry decorator we built.
        """
        Logger.info(f"--- Stage Started: {self.name} ---")
        
        try:
            return self.transform(df)
        except Exception as e:
            # If RetryHandler also fails after X attempts, this catch block 
            # handles the "745th record" DLQ/Skip logic.
            action = self.error_policy.get("action", "stop_job")
            
            if action == "skip_and_log":
                Logger.warning(f"!!! Stage {self.name} FAILED. Policy: SKIP. Moving records to DLQ.")
                # Future: Add logic to save 'df' to a Dead Letter table here
                return df 
            else:
                Logger.error(f"!!! Stage {self.name} CRITICAL FAILURE. Policy: STOP.")
                raise e