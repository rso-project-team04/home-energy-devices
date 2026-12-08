"""Use case: list all restaurants. Depends only on the repository port."""
from domain.entities import Device
from domain.ports import DeviceRepository


class ListDevices:
    def __init__(self, repository: DeviceRepository):
        self._repository = repository

    def __call__(self) -> list[Device]:
        return self._repository.list()
