"""Use case: turn off device, or raise a domain error if it is missing."""
from domain.entities import Device
from domain.ports import DeviceRepository, DeviceClient

from infrastructure.events import create_device_state_event

from .errors import DeviceNotFound, DeviceOffline, DeviceException

class TurnOffDevice:
    def __init__(
        self,
        repository: DeviceRepository,
        device_client: DeviceClient
    ):
        self._repository = repository
        self._device_client = device_client

    async def __call__(self, device_id: int) -> Device:
        device = self._repository.get(device_id)

        if device is None:
            raise DeviceNotFound(device_id)

        if not device.online:
            raise DeviceOffline()

        new_is_on = False
        new_power_draw = 0.0

        try:
            await self._device_client.turn_off(device)
            
        except Exception as exc:
            raise DeviceException() from exc

        new_device = device.copy(
            is_on=new_is_on,
            power_draw=new_power_draw
        )

        event = create_device_state_event(
            device.id,
            new_device.is_on
        )

        self._repository.save_with_event(new_device, event)

        return new_device
