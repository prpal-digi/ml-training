import grpc
import logging
from typing import Dict, Any
import sys
import os
from pathlib import Path


from grpc_generated import guardrail_pb2
from grpc_generated import guardrail_pb2_grpc
from config.constants import HOST_DOCKER_INTERNAL,GUARDRAIL_CLIENT_PORT

logger = logging.getLogger(__name__)


class GuardrailClient:
    def __init__(self, host: str = HOST_DOCKER_INTERNAL, port: int = GUARDRAIL_CLIENT_PORT):
        self.address = f"{host}:{port}"
        self.channel = None
        self.stub = None
        self._connect()

    def _connect(self):
        try:
            self.channel = grpc.insecure_channel(
                self.address)
            self.stub = guardrail_pb2_grpc.GuardrailServiceStub(self.channel)
            logger.info(f"✅ Connected to Guardrail service at {self.address}")
        except Exception as e:
            logger.error(f"❌ Failed to connect to Guardrail service: {e}")
            raise

    def check(self, correlation_id: str, user_id: str, raw_query: str) -> Dict[str, Any]:
        """
        Run guardrail check.
        Returns dict with allowed, reason, blocked_by, message.
        Fails open (allowed=True) if service is down.
        """
        try:
            request = guardrail_pb2.GuardrailRequest(
                correlation_id=correlation_id,
                user_id=user_id,
                raw_query=raw_query
            )

            response = self.stub.CheckGuardrails(request, timeout=10)

            logger.info(
                f"🛡️ Guardrail | allowed={response.allowed} "
                f"| blocked_by={response.blocked_by or 'none'}"
            )

            return {
                "allowed":    response.allowed,
                "reason":     response.reason     or None,
                "message":    response.message    or None,
                "blocked_by": response.blocked_by or None,
            }

        except grpc.RpcError as e:
            logger.error(f"❌ Guardrail gRPC error: {e.code()} - {e.details()}")
            # ✅ fail open — don't block pipeline if guardrail is down
            return {"allowed": True, "reason": f"guardrail error: {e.details()}"}

        except Exception as e:
            logger.error(f"❌ Guardrail unexpected error: {e}")
            return {"allowed": True, "reason": str(e)}

    def close(self):
        if self.channel:
            self.channel.close()
            logger.info("Guardrail gRPC channel closed")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()