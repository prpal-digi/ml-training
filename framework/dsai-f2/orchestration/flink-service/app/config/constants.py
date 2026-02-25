import os



KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
INPUT_TOPIC = os.getenv("INPUT_TOPIC", "input.text")
PROCESSING_TOPIC = os.getenv("PROCESSING_TOPIC", "processing.text")
TOPIC_SERVICE_HOST = os.getenv("TOPIC_SERVICE_HOST", "host.docker.internal")
TOPIC_SERVICE_PORT = int(os.getenv("TOPIC_SERVICE_PORT", 50052))
SENTIMENT_SERVICE_HOST =os.getenv("SENTIMENT_SERVICE_HOST", "host.docker.internal")
SENTIMENT_SERVICE_PORT=int(os.getenv("SENTIMENT_SERVICE_PORT",50053))
NER_SERVICE_HOST=os.getenv("NER_SERVICE_HOST","host.docker.internal")
NER_SERVICE_PORT=int(os.getenv("NER_SERVICE_PORT",50054))
ANOMALY_SERVICE_HOST=os.getenv("ANOMALY_SERVICE_HOST","host.docker.internal")
ANOMALY_SERVICE_PORT=int(os.getenv("ANOMALY_SERVICE_PORT",50056))
VISION_SERVICE_HOST=os.getenv("VISION_SERVICE_HOST","host.docker.internal")
VISION_SERVICE_PORT=int(os.getenv("VISION_SERVICE_PORT",50057))
TOPIC = "topic"
SENTIMENT ="sentiment"
NER = "ner"
