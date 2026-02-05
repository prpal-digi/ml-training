from typing import List, Optional
import json
from fastapi import FastAPI, UploadFile, Form, HTTPException
import logging
import os
import uuid
from datetime import datetime
from kafka import KafkaProducer, KafkaConsumer, KafkaAdminClient
import asyncio
from concurrent.futures import ThreadPoolExecutor
from contextlib import asynccontextmanager
from app.auth.authorize import validate_tenant_and_user
from app.storage.storage_service import store_file


app = FastAPI()

# Configuration
KAFKA_BOOTSTRAP = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
INPUT_TOPIC = os.getenv("INPUT_TOPIC", "input.text")
OUTPUT_TOPIC = os.getenv("OUTPUT_TOPIC", "output.text")
executor = ThreadPoolExecutor(max_workers=2)


def make_json_serializable(obj):
    if isinstance(obj, datetime):
        return obj.isoformat()
    return str(obj)

# ---------------- LOGGING SETUP ----------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("kafka-lifespan")

producer = None

logger.info(f"Resolved Kafka bootstrap = {KAFKA_BOOTSTRAP}")

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🔥🔥🔥 LIFESPAN STARTED 🔥🔥🔥", flush=True)

# ---------------- LIFESPAN ----------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    global producer

    logger.info("🚀 Application startup initiated")
    logger.info(f"Kafka bootstrap servers: {KAFKA_BOOTSTRAP}")

    max_retries = 10
    retry_delay = 5

    for attempt in range(1, max_retries + 1):
        try:
            logger.info(f"🔌 Attempt {attempt}/{max_retries} — connecting to Kafka...")

            producer = KafkaProducer(
                bootstrap_servers=KAFKA_BOOTSTRAP,
                value_serializer=lambda v: json.dumps(
                    v, default=make_json_serializable
                ).encode("utf-8"),
                request_timeout_ms=30000,
                max_block_ms=30000,
            )

            logger.info("✅ Kafka connection established successfully")
            break

        except Exception as e:
            logger.warning(
                f"⏳ Kafka not ready (attempt {attempt}/{max_retries}) — {type(e).__name__}: {e}"
            )

            if attempt < max_retries:
                logger.info(f"⏱️ Retrying in {retry_delay} seconds...")
                await asyncio.sleep(retry_delay)
            else:
                logger.error("❌ Kafka connection failed after all retry attempts")

    # ---- APP RUNS HERE ----
    yield

    # ---- SHUTDOWN ----
    logger.info("🛑 Application shutdown initiated")

    if producer:
        try:
            producer.close()
            logger.info("🔒 Kafka producer closed cleanly")
        except Exception as e:
            logger.error(f"⚠️ Error while closing Kafka producer: {e}")

async def wait_for_response(correlation_id: str, timeout: int = 30):
    loop = asyncio.get_event_loop()

    def _consume():
        consumer = KafkaConsumer(
            OUTPUT_TOPIC,
            bootstrap_servers=KAFKA_BOOTSTRAP,
            group_id=f"api-{uuid.uuid4()}",
            auto_offset_reset="latest",
            enable_auto_commit=True,
            value_deserializer=lambda m: json.loads(m.decode("utf-8"))
        )

        try:
            waited = 0
            while waited < timeout:
                records = consumer.poll(timeout_ms=1000)
                for tp, msgs in records.items():
                    for msg in msgs:
                        value = msg.value
                        if value.get("correlation_id") == correlation_id:
                            consumer.close()
                            return value
                waited += 1
            consumer.close()
            return None
        except Exception as e:
            consumer.close()
            return {"error": str(e)}

    return await asyncio.wait_for(loop.run_in_executor(executor, _consume), timeout=timeout)

@app.post("/apigateway/process-input")
async def process_input(
    request: str = Form(...),
    files: Optional[List[UploadFile]] = Form(None)
):
    # --------------------------------------------------
    # 1. Parse JSON payload
    # --------------------------------------------------
    payload = json.loads(request)
    
    tenant = payload["user_info"]["identity"]["tenant_id"]
    username = payload["user_info"]["identity"]["user_id"]
    api_key = payload["user_info"]["auth"]["api_key"]

    identity = validate_tenant_and_user(tenant, username, api_key)
    if not identity:
        raise HTTPException(status_code=401, detail="Invalid tenant or user or api key issue")

    # --------------------------------------------------
    # 2. Read file metadata from JSON payload
    # --------------------------------------------------
    file_metadata_list = payload.get("files", [])

    uploaded = []

    # --------------------------------------------------
    # 3. Upload files (MATCH BY FILE NAME, NOT ORDER)
    # --------------------------------------------------
    if files:
        if not file_metadata_list:
            raise HTTPException(
                status_code=400,
                detail="File metadata is required when files are uploaded"
            )

        # Build metadata lookup by file_name
        metadata_map = {
            meta["file_name"]: meta
            for meta in file_metadata_list
        }

        # Safety: duplicate file names in metadata
        if len(metadata_map) != len(file_metadata_list):
            raise HTTPException(
                status_code=400,
                detail="Duplicate file_name entries found in file metadata"
            )

        for f in files:
            metadata = metadata_map.get(f.filename)

            if not metadata:
                raise HTTPException(
                    status_code=400,
                    detail=f"No metadata found for uploaded file: {f.filename}"
                )

            access_level = metadata.get("access_level", "INTERNAL")
            storage_provider = metadata.get("storage_provider")

            uploaded.append(
                store_file(
                    customer_id=identity["customer_id"],
                    user_id=identity["user_id"],
                    upload_file=f,
                    access_level=access_level
                )
            )

        # Replace files only when upload happens
        payload["files"] = uploaded

    else:
        # No files uploaded → validation-only flow
        payload["files"] = []
        
    # --------------------------------------------------
    # 4. Response
    # --------------------------------------------------
    # return {
    #     **payload,
    #     "status": "SUCCESS"
    # }
    
    print(f"📤 payload: {payload}")
    correlation_id = payload["correlation_id"] or str(uuid.uuid4())

    print(f"📤 Sending: {correlation_id}")
    
    try:
        producer.send(INPUT_TOPIC, value=payload)
        logger.info(f"✅ Event sent to {INPUT_TOPIC}: {correlation_id}")
        producer.flush()

        response = await wait_for_response(correlation_id)

        return response if response else {"error": "No response from Flink"}
    
    except Exception as e:
        print(f"❌ Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    
    
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        if producer is None:
            return {
                "status": "starting",
                "kafka_connected": False,
                "kafka_bootstrap": KAFKA_BOOTSTRAP
            }
        
        admin = KafkaAdminClient(bootstrap_servers=KAFKA_BOOTSTRAP)
        topics = admin.list_topics()
        admin.close()
        return {
            "status": "healthy",
            "kafka_connected": True,
            "kafka_bootstrap": KAFKA_BOOTSTRAP,
            "available_topics": len(topics)
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "kafka_connected": False,
            "kafka_bootstrap": KAFKA_BOOTSTRAP,
            "error": str(e)
        }

