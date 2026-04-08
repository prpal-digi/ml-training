import grpc.aio
import logging
from config.constants import GRPC_KEEPALIVE_TIME_MS,GRPC_KEEPALIVE_TIMEOUT_MS,GRPC_MAX_SEND_MESSAGE_LENGTH,GRPC_MAX_RECEIVE_MESSAGE_LENGTH
logger = logging.getLogger(__name__)


class GrpcChannelPool:
    """
    Singleton channel pool — reuses channels instead of
    creating a new one per call. Saves handshake overhead.
    """
    def __init__(self):
        self._channels: dict[str, grpc.aio.Channel] = {}

    async def get_channel(self, address: str) -> grpc.aio.Channel:
        if address not in self._channels:
            self._channels[address] = grpc.aio.insecure_channel(
                address,
                options=[
                    ("grpc.keepalive_time_ms", GRPC_KEEPALIVE_TIME_MS),
                    ("grpc.keepalive_timeout_ms", GRPC_KEEPALIVE_TIMEOUT_MS),
                    ("grpc.max_send_message_length",   GRPC_MAX_SEND_MESSAGE_LENGTH),
                    ("grpc.max_receive_message_length",GRPC_MAX_RECEIVE_MESSAGE_LENGTH),
                ]
            )
            logger.info(f"✅ New gRPC channel created for {address}")
        return self._channels[address]

    async def close_all(self):
        for address, channel in self._channels.items():
            try:
                await channel.close()
                logger.info(f"🔒 gRPC channel closed: {address}")
            except Exception as e:
                logger.warning(f"⚠️ Error closing channel {address}: {e}")
        self._channels.clear()


# ✅ Singleton — import and use across all clients
channel_pool = GrpcChannelPool()