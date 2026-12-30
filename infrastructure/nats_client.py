import json
import logging
import os

import nats

logger = logging.getLogger(__name__)


class NatsClient:

    def __init__(self):
        self.nc = None
        self.js = None

    async def connect(self):
        if self.nc and not self.nc.is_closed:
            if self.nc.is_connected:
                return

            raise ConnectionError("NATS is reconnecting")

        url = os.getenv("NATS_URL", "nats://localhost:4222")

        self.nc = await nats.connect(
            servers=[url],
            max_reconnect_attempts=-1,
            reconnect_time_wait=2,
            connect_timeout=3,
        )

        self.js = self.nc.jetstream()

        logger.info("Connected to NATS")

    async def publish(self, subject: str, event_id: str, payload: dict):
        if not self.nc or not self.nc.is_connected:
            raise ConnectionError("NATS is not connected")

        await self.js.publish(
            subject,
            json.dumps(payload).encode("utf-8"),
            headers={
                "Nats-Msg-Id": str(event_id)
            }
        )

    async def close(self):
        if self.nc and not self.nc.is_closed:
            await self.nc.drain()
            logger.info("NATS connection closed")
