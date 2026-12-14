"""Use case: toggle device on or off, or raise a domain error if it is missing."""
from domain.entities import Device
from domain.ports import DeviceRepository

from .errors import DeviceNotFound, DeviceOffline


class ToggleDevice:
    def __init__(self, repository: DeviceRepository):
        self._repository = repository

    def __call__(self, device_id: int) -> Device:
        device = self._repository.toggle_on_off(device_id)
        if device is None:
            raise DeviceNotFound(device_id)
        if not device.online:
            raise DeviceOffline()
        return device
