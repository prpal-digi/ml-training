import grpc
import logging
from typing import Dict, Any, List
import grpc.aio
import asyncio
from clients.channel_pool import channel_pool
from config.constants import HOST_DOCKER_INTERNAL,NER_CLIENT_PORT
from grpc_generated import ner_pb2
from grpc_generated import ner_pb2_grpc

logger = logging.getLogger(__name__)


class NERClient:
    def __init__(self, host: str = HOST_DOCKER_INTERNAL, port: int = NER_CLIENT_PORT):
        self.address = f"{host}:{port}"
        self.channel = None
        self.stub = None
        self._connect()

    async def _connect(self):
        try:
            channel = await channel_pool.get_channel(self.address)
            self.stub = ner_pb2_grpc.NERServiceStub(channel)
            logger.info(f"✅ Connected to NER service at {self.address}")
        except Exception as e:
            logger.error(f"❌ Failed to connect to NER service: {e}")
            raise

    async def extract(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        try:
            from google.protobuf.struct_pb2 import Struct
            meta = Struct()
            meta.update(payload.get("metadata", {}))

            request = ner_pb2.FlinkEvent(
                correlation_id=payload.get("correlation_id", ""),
                user_id=payload.get("user_id", ""),
                user_roles=payload.get("user_roles", []),
                raw_query=payload.get("raw_query", ""),
                label_type=payload.get("label_type", ""),
                metadata=meta
            )

            response = await self.stub.ExtractEntities(request, timeout=30)

            # Convert repeated EntityDetail to list of dicts
            entities = [
                {
                    "entity_type": e.entity_type,
                    "word": e.word,
                    "score": e.score
                }
                for e in response.extracted_entities
            ]

            result = {
                "correlation_id": response.correlation_id,
                "extracted_entities": entities,
                "entity_count": int(response.metadata.get("entity_count", 0))
            }

            logger.info(f"✅ NER extracted {len(entities)} entities")
            return result

        except grpc.RpcError as e:
            logger.error(f"❌ gRPC call failed: {e.code()} - {e.details()}")
            raise
        except Exception as e:
            logger.error(f"❌ NER extraction failed: {e}")
            raise

    def close(self):
        if self.channel:
            self.channel.close()
            logger.info("NER gRPC channel closed")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()