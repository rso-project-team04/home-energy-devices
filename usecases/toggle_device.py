"""Use case: toggle device on or off, or raise a domain error if it is missing.
This use-case is not used anymore and will be deleted in the future"""
from domain.entities import Device
from domain.ports import DeviceRepository, DeviceClient

from infrastructure.events import create_device_state_event

from .errors import DeviceNotFound, DeviceOffline, DeviceException

class ToggleDevice:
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

        new_is_on = not device.is_on
        new_power_draw = (
            device.power_rating if new_is_on else 0.0
        )

        try:
            if new_is_on:
                await self._device_client.turn_on(device)
            else:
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
