"""Composition root for the restaurants service.

This is the only module that touches every layer: it reads configuration,
builds the outer-ring adapter, injects it into the use cases, mounts the web
router, and exposes `app` for `uvicorn main:app`.

Persistence is chosen here, by configuration: if DATABASE_URL is set the
PostgreSQL adapter is used, otherwise the in-memory one. The domain and use
cases do not change either way.
"""
import os

from fastapi import FastAPI

from adapters.repositories import (
    InMemoryDeviceRepository,
    PostgresDeviceRepository,
)
from domain.ports import DeviceRepository
from usecases.get_device import GetDevice
from usecases.list_devices import ListDevices
from usecases.toggle_device import ToggleDevice
from web.api import create_router



def build_repository() -> DeviceRepository:
    dsn = os.getenv("DATABASE_URL")
    if dsn:
        return PostgresDeviceRepository(dsn)
    return InMemoryDeviceRepository()



def create_app() -> FastAPI:
    repository = build_repository()
    app = FastAPI(title="Devices service")
    app.include_router(
        create_router(ListDevices(repository),GetDevice(repository),ToggleDevice(repository))
    )
    return app


app = create_app()
