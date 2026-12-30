import asyncio
import logging

logger = logging.getLogger(__name__)


class OutboxPublisher:

    def __init__(self, repository, nats_client):
        self.repository = repository
        self.nats = nats_client
        self.stop_event = asyncio.Event()

    async def start(self):
        logger.info("Outbox publisher started")

        try:
            while not self.stop_event.is_set():

                try:
                    # Ensure NATS is connected.
                    if not self.nats.nc or not self.nats.nc.is_connected:
                        logger.info("NATS unavailable. Attempting connection...")
                        await self.nats.connect()

                    events = self.repository.get_unpublished_events()

                    for event in events:
                        if self.stop_event.is_set():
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

                        except asyncio.CancelledError:
                            raise

                        except Exception:
                            logger.exception(
                                "Could not publish event %s",
                                event["id"]
                            )

                            if not self.nats.nc or not self.nats.nc.is_connected:
                                break

                except asyncio.CancelledError:
                    raise

                except Exception:
                    logger.exception("Outbox polling failed")

                # Wait 5 seconds, but allow immediate shutdown.
                try:
                    await asyncio.wait_for(
                        self.stop_event.wait(),
                        timeout=5
                    )
                except asyncio.TimeoutError:
                    pass

        except asyncio.CancelledError:
            logger.info("Outbox publisher task cancelled")
            raise

        finally:
            logger.info("Outbox publisher stopped")

    def stop(self):
        self.stop_event.set()