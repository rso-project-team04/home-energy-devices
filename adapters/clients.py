import httpx

from domain.entities import Device
from domain.ports import DeviceClient


class SimulatorDeviceClient(DeviceClient):

    def __init__(self, base_url: str):
        self.client = httpx.AsyncClient(
            base_url=base_url,
            timeout=10.0
        )

    async def get_state(self, device: Device) -> Device:
        response = await self.client.get(
            # f"/api/devices/{device.external_id}/state"
            f"/api/devices/{device.external_id}"
        )
        
        response.raise_for_status()
        response_json = response.json()
        state_device = device.copy(
            is_on = response_json["is_on"],
            power_draw = response_json["power_draw"],
            power_rating = response_json["power_rating"],
            online = response_json["online"],
        )
        # return response_json
        return state_device

    async def turn_on(self, device: Device) -> bool:
        response = await self.client.put(
            f"/api/devices/{device.external_id}/on"
        )

        # response.raise_for_status()
        return True

    async def turn_off(self, device: Device) -> bool:
        response = await self.client.put(
            f"/api/devices/{device.external_id}/off"
        )

        # response.raise_for_status()
        return True

    async def close(self):
        await self.client.aclose()

class TestDeviceClient(DeviceClient):
    def __init__(self, base_url: str = ""):
        pass
    async def get_state(self, device: Device) -> Device:
        state_device = device.copy()
        return state_device
    async def turn_on(self, device: Device) -> bool:
        return True
    async def turn_off(self, device: Device) -> bool:
        return True
    async def close(self):
        pass
