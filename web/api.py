"""Web layer: the FastAPI delivery mechanism.

It receives the injected use cases, exposes them as HTTP routes, and
translates domain errors into HTTP status codes. This is the only place that
imports FastAPI.
"""
from dataclasses import asdict

from fastapi import APIRouter, HTTPException

from usecases.errors import DeviceNotFound
from usecases.get_device import GetDevice
from usecases.list_devices import ListDevices


def create_router(list_devices: ListDevices, get_device: GetDevice) -> APIRouter:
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

    return router
