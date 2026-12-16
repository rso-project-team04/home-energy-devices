"""Use case: toggle device on or off, or raise a domain error if it is missing."""
from domain.entities import Device
from domain.ports import DeviceRepository, DeviceClient

from .errors import DeviceNotFound, DeviceOffline, DeviceException

from datetime import datetime, timezone
from uuid import uuid4


def create_device_state_event(device_id: int, state: bool) -> dict:
    event_id = str(uuid4())
    subject = f"device.{device_id}.state.on"

    return {
        "id": event_id,
        "subject": subject,
        "payload": {
            "specversion": "1.0",
            "id": event_id,
            "source": "/device-service",
            "type": "si.rso.homeenergy.StanjeNapraveSpremenjeno.v1",
            # CloudEvents subject is the device id (string), not the NATS subject
            "subject": str(device_id),
            "time": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "datacontenttype": "application/json",
            "data": {
                "attribute": "on",
                "value": state,
                "unit": None,
                "trigger": "user"
            }
        }
    }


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
