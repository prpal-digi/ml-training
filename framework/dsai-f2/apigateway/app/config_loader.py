import json
import os

with open("app/config/config.json", "r", encoding="utf-8") as f:
    CONFIG = json.load(f)

ENVIRONMENT = CONFIG.get("environment", "DEV")

def load_config(path="app/config/config.json"):
    with open(path, "r") as f:
        config = json.load(f)

    db = config["database"]
    db["password"] = os.getenv("DB_PASSWORD", db.get("password"))

    return config