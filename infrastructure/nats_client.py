import nats
import os


class NatsClient:

    def __init__(self):
        self.nc = None
        self.js = None

    async def connect(self):
        url = os.getenv("NATS_URL", "nats://localhost:4222")

        self.nc = await nats.connect(url)
        self.js = self.nc.jetstream()

    async def publish(self, subject: str, event_id: str, payload: dict):
        import json

        await self.js.publish(
            subject,
            json.dumps(payload).encode("utf-8"),
            headers={
                "Nats-Msg-Id": event_id
            }
        )

    async def close(self):
        if self.nc:
            await self.nc.drain()
