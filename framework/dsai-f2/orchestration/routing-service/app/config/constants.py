import os
# ============ CONFIGURATION ============
KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
PROCESSING_TOPIC = os.getenv("PROCESSING_TOPIC", "processing.text")
OUTPUT_TOPIC = os.getenv("OUTPUT_TOPIC", "output.text")

# Agent endpoints
RAG_URL    = os.getenv("RAG_URL",    "http://host.docker.internal:9090/rag")
API_URL    = os.getenv("API_URL",    "http://host.docker.internal:9090/api")
CUSTOM_URL = os.getenv("CUSTOM_URL", "http://host.docker.internal:9090/custom")