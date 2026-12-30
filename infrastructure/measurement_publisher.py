from domain.ports import MeasurementPublisher
import json

class NatsMeasurementPublisher(MeasurementPublisher):

    def __init__(self, nats_client):
        self.nats_client = nats_client

    async def publish(self, event: dict) -> None:
        await self.nats_client.publish(
            event["subject"],
            str(event["id"]),
            event["payload"]
        )