import asyncio
import json
import os
from contextlib import asynccontextmanager
from concurrent.futures import ThreadPoolExecutor

from fastapi import FastAPI
from kafka import KafkaProducer

# Admin routes
from app.admin_gateway.api.v1.routes import auth, customers, idp_config
from app.admin_gateway.api.v1.routes import health as admin_health

# Public routes
from app.public_gateway.api.v1.routes import ingest
from app.public_gateway.api.v1.routes import health as public_health

# Middleware
from app.middleware.admin_guard  import AdminGuardMiddleware
from app.middleware.public_guard import PublicGuardMiddleware
from app.middleware.correlation  import CorrelationMiddleware

# Exceptions
from app.common.exceptions import register_exception_handlers
from app.utils.logger import get_logger

logger = get_logger(__name__)

KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
INPUT_TOPIC     = os.getenv("INPUT_TOPIC",  "input.text")
OUTPUT_TOPIC    = os.getenv("OUTPUT_TOPIC", "output.text")
KAFKA_ENABLED    = os.getenv("KAFKA_ENABLED", "true").lower() == "true"
executor        = ThreadPoolExecutor(max_workers=2)


def make_json_serializable(obj):
    from datetime import datetime
    if isinstance(obj, datetime):
        return obj.isoformat()
    return str(obj)


@asynccontextmanager
async def lifespan(app: FastAPI):
    producer = None

    if not KAFKA_ENABLED:
        # ── Dev mode: skip Kafka entirely ──
        logger.warning("KAFKA_ENABLED=false — Kafka disabled. Ingest endpoints will not publish events.")
    else:
        logger.info(f"Connecting to Kafka: {KAFKA_BOOTSTRAP}")
        for attempt in range(1, 3):
            try:
                producer = KafkaProducer(
                    bootstrap_servers = KAFKA_BOOTSTRAP,
                    value_serializer  = lambda v: json.dumps(
                        v, default=make_json_serializable
                    ).encode("utf-8"),
                    request_timeout_ms = 20000,
                    max_block_ms       = 20000,
                )
                logger.info("Kafka connected successfully")
                break
            except Exception as e:
                logger.warning(f"Kafka attempt {attempt}/3 failed: {e}")
                if attempt < 3:
                    await asyncio.sleep(5)
                else:
                    logger.error(
                        "Kafka unavailable after all retries. "
                        "Set KAFKA_ENABLED=false in .env to skip Kafka in dev mode."
                    )

    app.state.producer    = producer
    app.state.executor    = executor
    app.state.kafka_boot  = KAFKA_BOOTSTRAP
    app.state.input_topic = INPUT_TOPIC
    app.state.output_topic = OUTPUT_TOPIC
    app.state.kafka_enabled = KAFKA_ENABLED

    yield

    logger.info("Shutting down...")
    if producer:
        producer.close()
        logger.info("Kafka producer closed")


app = FastAPI(title="DSAI Gateway", version="1.0.0", lifespan=lifespan)

# ── Middleware (bottom runs first) ──
app.add_middleware(AdminGuardMiddleware)
app.add_middleware(PublicGuardMiddleware)
app.add_middleware(CorrelationMiddleware)

# ── Admin Gateway ──
app.include_router(admin_health.router, prefix="/admin/api/v1/health",    tags=["Admin - Health"])
app.include_router(auth.router,         prefix="/admin/api/v1/auth",      tags=["Admin - Auth"])
app.include_router(customers.router,    prefix="/admin/api/v1/customers",  tags=["Admin - Customers"])
app.include_router(idp_config.router,   prefix="/admin/api/v1/idp",       tags=["Admin - IDP Config"])

# ── Public Gateway ──
app.include_router(public_health.router, prefix="/public/api/v1/health",  tags=["Public - Health"])
app.include_router(ingest.router,        prefix="/public/api/v1/ingest",  tags=["Public - Ingest"])

register_exception_handlers(app)
