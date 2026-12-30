"""Web layer: the FastAPI delivery mechanism.

It receives the injected use cases, exposes them as HTTP routes, and
translates domain errors into HTTP status codes. This is the only place that
imports FastAPI.
"""
from dataclasses import asdict

from fastapi import APIRouter, HTTPException

from usecases.errors import DeviceNotFound, DeviceOffline, DeviceException
from usecases.get_device import GetDevice
from usecases.list_devices import ListDevices
from usecases.set_online import SetOnline
from usecases.turn_on_device import TurnOnDevice
from usecases.turn_off_device import TurnOffDevice


def create_router(list_devices: ListDevices, get_device: GetDevice, turn_on_device: TurnOnDevice, turn_off_device: TurnOffDevice, set_online: SetOnline) -> APIRouter:
    router = APIRouter()

    @router.get("/health")
    def health():
        return {"status": "ok"}

    @router.get("/devices")
    def list_all():
        return [asdict(r) for r in list_devices()]

    @router.get("/devices/{device_id}")
    def get_one(device_id: int):
        try:
            return asdict(get_device(device_id))
        except DeviceNotFound:
            raise HTTPException(status_code=404, detail=f"Device '{device_id}' not found")

    @router.put("/devices/{device_id}/on")
    async def turn_on(device_id: int):
        try:
            return asdict(await turn_on_device(device_id))
        except DeviceNotFound:
            raise HTTPException(status_code=404, detail=f"Device '{device_id}' not found")
        except DeviceOffline:
            raise HTTPException(status_code=503, detail=f"Device '{device_id}' is unavailable (offline)")
        except DeviceException:
            raise HTTPException(status_code=503, detail=f"Device '{device_id}' is unavailable (unknown error)")
    
    @router.put("/devices/{device_id}/off")
    async def turn_off(device_id: int):
        try:
            return asdict(await turn_off_device(device_id))
        except DeviceNotFound:
            raise HTTPException(status_code=404, detail=f"Device '{device_id}' not found")
        except DeviceOffline:
            raise HTTPException(status_code=503, detail=f"Device '{device_id}' is unavailable (offline)")
        except DeviceException:
            # set_online_status(device_id, False)
            raise HTTPException(status_code=503, detail=f"Device '{device_id}' is unavailable (unknown error)")
        
            
    
    @router.put("/devices/{device_id}/online/{status}")
    def set_online_status(device_id: int, status: bool):
        # print(f"Setting online status of device {device_id} to {status}.")
        try:
            return asdict(set_online(device_id, status))
        except DeviceNotFound:
            raise HTTPException(status_code=404, detail=f"Device '{device_id}' not found")
        except DeviceOffline:
            raise HTTPException(status_code=503, detail=f"Device '{device_id}' is unavailable (offline)")
    
    return router
