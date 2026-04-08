# clients/vision_client.py
import grpc
import logging
from typing import Dict, Any
import grpc.aio
import asyncio
from clients.channel_pool import channel_pool
from grpc_generated import vision_pb2
from grpc_generated import vision_pb2_grpc
from google.protobuf.struct_pb2 import Struct
from config.constants import HOST_DOCKER_INTERNAL, VISION_CLIENT_PORT
logger = logging.getLogger(__name__)


class VisionClient:
    def __init__(self, host: str = HOST_DOCKER_INTERNAL, port: int = VISION_CLIENT_PORT):
        self.address = f"{host}:{port}"
        self.channel = None
        self.stub = None
        self._connect()

    async def _connect(self):
        try:
            channel = await channel_pool.get_channel(self.address)
            self.stub = vision_pb2_grpc.VisionServiceStub(channel)
            logger.info(f"✅ Connected to Vision service at {self.address}")
        except Exception as e:
            logger.error(f"❌ Failed to connect to Vision service: {e}")
            raise

    async def extract(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        try:
            meta = Struct()
            meta.update(payload.get("metadata", {}))
            logger.info("meta",meta)
            request = vision_pb2.FlinkEvent(
                correlation_id=payload.get("correlation_id", ""),
                user_id=payload.get("user_id", ""),
                user_roles=payload.get("user_roles", []),
                raw_query=payload.get("raw_query", ""),
                label_type=payload.get("label_type", ""),
                metadata=meta
            )

            response = await self.stub.ExtractText(request, timeout=60)  # longer timeout for OCR

            return {
                "correlation_id": response.correlation_id,
                "extracted_text": response.extracted_text,
                "file_name": response.file_name,
                "file_type": response.file_type,
                "char_count": response.char_count,
                "success": response.success,
                "error": response.error or None
            }

        except grpc.RpcError as e:
            logger.error(f"❌ Vision gRPC call failed: {e.code()} - {e.details()}")
            raise
        except Exception as e:
            logger.error(f"❌ Vision extraction failed: {e}")
            raise

    def close(self):
        if self.channel:
            self.channel.close()
            logger.info("Vision gRPC channel closed")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()