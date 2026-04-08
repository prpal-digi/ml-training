import grpc
import grpc.aio
import asyncio


import logging
from typing import Dict, List, Any

from grpc_generated  import topic_pb2
from grpc_generated  import topic_pb2_grpc
from clients.channel_pool import channel_pool
from config.constants import HOST_DOCKER_INTERNAL, TOPIC_CLIENT_PORT
logger = logging.getLogger(__name__)

class TopicClient:
    def __init__(self, host: str = HOST_DOCKER_INTERNAL, port: int = TOPIC_CLIENT_PORT):
        """
        Initialize the Topic gRPC client.
        
        Args:
            host: Hostname of the topic service (use service name in Docker)
            port: Port of the topic service
        """
        self.address = f"{host}:{port}"
        self.channel = None
        self.stub = None
        self._connect()
    
    async def _connect(self):
        """Establish connection to the gRPC server."""
        try:
            # self.channel = grpc.insecure_channel(self.address) 
            channel = await channel_pool.get_channel(self.address)
            self.stub = topic_pb2_grpc.TopicServiceStub(channel)
            logger.info(f"✅ Connected to Topic service at {self.address}")
        except Exception as e:
            logger.error(f"❌ Failed to connect to Topic service: {e}")
            raise
    
    async def classify(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Call the topic classification service.
        
        Args:
            payload: Dictionary containing classification parameters
            
        Returns:
            Dictionary with classification results
        """
        try:
            # Create request
            request = topic_pb2.FlinkEvent(
                correlation_id=payload.get("correlation_id", ""),
                user_id=payload.get("user_id", ""),
                user_roles=payload.get("user_roles", []),
                raw_query=payload.get("raw_query", ""),
                label_type=payload.get("label_type", "candidate_labels"),
                metadata=payload.get("metadata", {})
            )
            
            # Make gRPC call
            response = await self.stub.ClassifyTopic(request)
            
            # Convert response to dictionary
            result = {
                "correlation_id": response.correlation_id,
                "primary_topic": response.primary_topic,
                "confidence_score": response.confidence_score
            }
            
            logger.info(f"Topic classification result: {result['primary_topic']}")
            return result
            
        except asyncio.TimeoutError:
            logger.error(f"❌ Topic gRPC timed out")
            raise
        except grpc.aio.AioRpcError as e:
            logger.error(f"❌ Topic gRPC error: {e.code()} - {e.details()}")
            raise
    
    def close(self):
        """Close the gRPC channel."""
        if self.channel:
            self.channel.close()
            logger.info("Topic gRPC channel closed")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()