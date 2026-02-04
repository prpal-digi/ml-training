from app.core.config_loader import load_yaml


class AppConfig:
    _instance = None

    def __init__(self):
        self.llm = load_yaml("configs/llm.yaml")["llm"]

    @classmethod
    def get(cls):
        if cls._instance is None:
            cls._instance = AppConfig()
        return cls._instance
