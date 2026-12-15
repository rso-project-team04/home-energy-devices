"""Ports: the abstract interfaces the use cases depend on.

An adapter in the outer ring (in-memory or PostgreSQL) implements this; the
use cases never know which one they got.
"""
from abc import ABC, abstractmethod

from .entities import Device

# could be async ...
class DeviceRepository(ABC):
    @abstractmethod
    def list(self) -> list[Device]:
        ...

    @abstractmethod
    def get(self, device_id: int) -> Device | None:
        ...

    @abstractmethod
    def save(self, device: Device) -> None:
        pass

    

class DeviceClient(ABC):
    @abstractmethod
    async def get_state(self, device: Device) -> dict:
        ...

    @abstractmethod
    async def turn_on(self, device: Device) -> None:
        ...

    @abstractmethod
    async def turn_off(self, device: Device) -> None:
        ...

