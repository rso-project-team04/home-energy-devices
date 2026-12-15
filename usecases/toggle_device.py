"""Use case: toggle device on or off, or raise a domain error if it is missing."""
from domain.entities import Device
from domain.ports import DeviceRepository, DeviceClient

from .errors import DeviceNotFound, DeviceOffline, DeviceException


class ToggleDevice:
    def __init__(
        self,
        repository: DeviceRepository,
        device_client: DeviceClient
        ):
        self._repository = repository
        self._device_client = device_client

    async def __call__(self, device_id: int) -> Device | None:
        device = self._repository.get(device_id)

        if device is None:
            raise DeviceNotFound(device_id)
        elif not device.online:
            raise DeviceOffline()

        new_is_on = False
        new_power_draw = 0.0
        try:
            if device.is_on:
                await self._device_client.turn_off(device)
            else:
                await self._device_client.turn_on(device)
                new_is_on = True
                new_power_draw = device.power_rating
        except:
            # new_device = device.copy(online=False)
            # self._repository.save(new_device)
            raise DeviceException()
        
        new_device = device.copy(is_on=new_is_on, power_draw=new_power_draw)
        self._repository.save(new_device)
        return new_device

    # def __call__(self, device_id: int) -> Device:
    #     # device = self._repository.toggle_on_off(device_id)
    #     device = self._repository.get(device_id)
    #     if device is None:
    #         raise DeviceNotFound(device_id)
    #     elif not device.online:
    #         raise DeviceOffline()
    #     else:
    #         new_is_on, new_power_draw = False, 0.0
    #         if not device.is_on:
    #             new_is_on, new_power_draw = True, device.power_rating
    #         new_device = Device(
    #             id=device.id,
    #             name=device.name,
    #             room=device.roomid,
    #             power_rating=device.power_rating,
    #             power_draw=new_power_draw,
    #             is_on=new_is_on,
    #             online=device.online
    #         )
    #         self._repository.save(new_device)
    #         return new_device
    
    # async def execute(self, device_id: int) -> Device | None:
    #     device = self.repository.get(device_id)

    #     if device is None:
    #         raise DeviceNotFound(device_id)
    #     elif not device.online:
    #         raise DeviceOffline()

    #     if device.is_on:
    #         await self.device_client.turn_off(device)
    #         device.is_on = False
    #         device.power_draw = 0.0
    #     else:
    #         await self.device_client.turn_on(device)
    #         device.is_on = True
    #         device.power_draw = device.power_rating

    #     self.repository.save(device)

    #     return device
