from infrastructure.events import create_device_measurement_event
import asyncio
import logging
from usecases.errors import DeviceNotFound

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
        devices = self.repository.list()

        for device in devices:
            if device.online:
                try:
                    state_device = await self.client.get_state(device)
                    # only if device is online and is on
                    if state_device.online:
                        # first: make sure state is consistent with database
                        # if device changes its power or is turned off, it should get updated in database
                        if state_device.is_on != device.is_on or state_device.power_draw != device.power_draw:
                            self.repository.save(
                                device.copy(
                                    is_on = state_device.is_on,
                                    power_draw = state_device.power_draw
                                )
                            )
                        
                        # dispatch event, if it is on
                        if state_device.is_on:
                            event = create_device_measurement_event(
                                device_id = device.id,
                                power_draw = state_device.power_draw
                                )
                            await self.publisher.publish(event)
                                
                    else:
                        # device is not online, should get marked offline
                        self.repository.save(device.copy(online=False)) # save with event?
                    
                except Exception:
                    # should set device to 'offline'
                    self.repository.save(device.copy(online=False))
                    # logger.exception(
                    #     "Failed to measure device %s",
                    #     device.id
                    # )
            else:
                # probe: if still unreachable, keep unchanged
                try:
                    state_device = await self.client.get_state(device)
                    # only if device is online and is on
                    if state_device.online:
                        self.repository.save(device.copy(online=True))
                        if state_device.is_on:
                            event = create_device_measurement_event(
                                device_id = device.id,
                                power_draw = state_device.power_draw
                                )
                            await self.publisher.publish(event)
                    
                    # if device changes its power or is turned off, it should get updated in database
                    else:
                        # device is still not online, pass
                        pass
                    
                except Exception:
                    pass
                    # logger.exception(
                    #     "Device %s is still offline.",
                    #     device.id
                    # )

    async def start(self) -> None:
        self._running = True

        while self._running:
            await self.measure_all()
            await asyncio.sleep(self.interval)

    def stop(self) -> None:
        self._running = False