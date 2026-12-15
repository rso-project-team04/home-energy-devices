import httpx

from domain.entities import Device
from domain.ports import DeviceClient


class SimulatorDeviceClient(DeviceClient):

    def __init__(self, base_url: str):
        self.client = httpx.AsyncClient(
            base_url=base_url,
            timeout=10.0
        )

    async def get_state(self, device: Device) -> dict:
        response = await self.client.get(
            f"/api/devices/{device.external_id}/state"
        )

        response.raise_for_status()
        return response.json()

    async def turn_on(self, device: Device) -> bool:
        response = await self.client.put(
            f"/api/devices/{device.external_id}/on"
        )

        response.raise_for_status()
        return True

    async def turn_off(self, device: Device) -> bool:
        response = await self.client.put(
            f"/api/devices/{device.external_id}/off"
        )

        response.raise_for_status()
        return True

    async def close(self):
        await self.client.aclose()

class TestDeviceClient(DeviceClient):
    def __init__(self):
        pass
    async def get_state(self, device: Device) -> dict:
        return device.__dict__()
    async def turn_on(self, device: Device) -> bool:
        return True
    async def turn_off(self, device: Device) -> bool:
        return True
