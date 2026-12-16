import asyncio
import logging

logger = logging.getLogger(__name__)


class OutboxPublisher:

    def __init__(self, repository, nats_client):
        self.repository = repository
        self.nats = nats_client
        self.running = False

    async def start(self):
        self.running = True

        while self.running:
            try:
                events = self.repository.get_unpublished_events()

                for event in events:
                    if not self.running:
                        break

                    try:
                        await self.nats.publish(
                            event["subject"],
                            str(event["id"]),
                            event["payload"]
                        )

                        self.repository.mark_event_published(
                            event["id"]
                        )

                        logger.info(
                            "Published event %s",
                            event["id"]
                        )

                    except Exception:
                        logger.exception(
                            "Could not publish event %s",
                            event["id"]
                        )

            except Exception:
                logger.exception("Outbox polling failed")

            await asyncio.sleep(2)

    def stop(self):
        self.running = False
