from pathlib import Path
from app.model.models import SentimentModelConfig

CONFIG_PATH = Path(__file__).resolve().parent / "sentiment_model_config.json"

SENTIMENT_MODEL_CONFIG = SentimentModelConfig.from_json(CONFIG_PATH)

provider_name = SENTIMENT_MODEL_CONFIG.provider
provider_cfg = getattr(SENTIMENT_MODEL_CONFIG, provider_name)

MODEL_NAME = provider_cfg.model_name
MODEL_URL = provider_cfg.model_url
API_KEY = provider_cfg.api_key
ENDPOINT = SENTIMENT_MODEL_CONFIG.endpoint
