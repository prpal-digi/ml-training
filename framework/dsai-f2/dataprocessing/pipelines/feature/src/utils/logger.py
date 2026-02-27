import logging
import sys

class Logger:
    """
    This class wraps Python's built-in logging module to provide 
    a single, consistent 'Voice' for the DSAI framework.
    """
    _logger = None

    @classmethod
    def _initialize(cls):
        """Sets up the logger configuration once."""
        if cls._logger is None:
            # Create a unique logger for our framework
            cls._logger = logging.getLogger("DSAI_Framework")
            cls._logger.setLevel(logging.INFO)

            # Create a consistent format: YYYY-MM-DD HH:MM:SS | LEVEL | MESSAGE
            formatter = logging.Formatter(
                '%(asctime)s | %(levelname)s | %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )

            # Direct the output to the terminal console
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setFormatter(formatter)
            cls._logger.addHandler(console_handler)

    @classmethod
    def info(cls, message: str):
        """Use this for general progress updates."""
        cls._initialize()
        cls._logger.info(message)

    @classmethod
    def error(cls, message: str):
        """Use this when something breaks."""
        cls._initialize()
        cls._logger.error(f"❌ {message}")

    @classmethod
    def warning(cls, message: str):
        """Use this for alerts that don't stop the job."""
        cls._initialize()
        cls._logger.warning(f"⚠️ {message}")