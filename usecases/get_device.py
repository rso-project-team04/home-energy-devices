"""Use case: fetch one restaurant, or raise a domain error if it is missing."""
from domain.entities import Device
from domain.ports import DeviceRepository

from .errors import DeviceNotFound


class GetDevice:
    def __init__(self, repository: DeviceRepository):
        self._repository = repository

    def __call__(self, device_id: int) -> Device:
        device = self._repository.get(device_id)
        if device is None:
            raise DeviceNotFound(device_id)
        return device
