from infrastructure.events import create_device_measurement_event
import asyncio
import logging
from domain.entities import Device

logger = logging.getLogger(__name__)

class DeviceMeter:

    def __init__(
        self,
        repository,
        device_client,
        publisher,
        interval: float = 5.0
    ):
        self.repository = repository
        self.client = device_client
        self.publisher = publisher
        self.interval = interval
        self._running = False

    async def measure_all(self) -> None:
        # ask all devices at once, so a slow one does not delay the others
        devices = self.repository.list()
        await asyncio.gather(*(self._measure_safely(device) for device in devices))

    async def _measure_safely(self, device: Device) -> None:
        try:
            await self._measure(device)
        except Exception:
            # one failing device must not stop the others
            logger.exception("Failed to process device %s", device.id)

    async def _measure(self, device: Device) -> None:
        # Only a failed read means the device is unreachable. Database and NATS
        # errors are handled separately and never mark the device offline.
        try:
            state = await self.client.get_state(device)
        except Exception as exc:
            if device.online:
                logger.warning("Device %s is unreachable, marking it offline: %r", device.id, exc)
                self.repository.save(device.copy(online=False))
            return

        if not state.online:
            if device.online:
                self.repository.save(device.copy(online=False))
            return

        # make sure the database matches the actual state of the device
        updated = device.copy(
            is_on=state.is_on,
            power_draw=state.power_draw,
            online=True,
        )
        if updated != device:
            self.repository.save(updated)

        # also sent when the device is off (0 W): telemetry can then tell a device
        # that is switched off from one that stopped reporting
        event = create_device_measurement_event(
            device_id=device.id,
            power_draw=state.power_draw if state.is_on else 0.0,
        )
        try:
            await self.publisher.publish(event)
        except Exception as exc:
            logger.warning("Could not publish measurement of device %s: %r", device.id, exc)

    async def start(self) -> None:
        self._running = True

        while self._running:
            try:
                await self.measure_all()
            except Exception:
                # e.g. the database is not ready yet: try again next time
                logger.exception("Measuring failed, retrying in %s s", self.interval)
            await asyncio.sleep(self.interval)

    def stop(self) -> None:
        self._running = False
