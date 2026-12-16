"""Use case: set device status to offline or online"""
from domain.entities import Device
from domain.ports import DeviceRepository

from .errors import DeviceNotFound
from dataclasses import replace


class SetOnline:
    def __init__(self, repository: DeviceRepository):
        self._repository = repository

    def __call__(self, device_id: int, status: bool) -> Device:
        device = self._repository.get(device_id)
        if device is None:
            raise DeviceNotFound(device_id)
        new_device = device.copy(online=status)
        self._repository.save(new_device)
        return new_device
