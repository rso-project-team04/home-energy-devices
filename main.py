"""Composition root for the restaurants service.

This is the only module that touches every layer: it reads configuration,
builds the outer-ring adapter, injects it into the use cases, mounts the web
router, and exposes `app` for `uvicorn main:app`.

Persistence is chosen here, by configuration: if DATABASE_URL is set the
PostgreSQL adapter is used, otherwise the in-memory one. The domain and use
cases do not change either way.
"""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI

from adapters.repositories import (
    InMemoryDeviceRepository,
    PostgresDeviceRepository,
)
from adapters.clients import SimulatorDeviceClient, TestDeviceClient

from domain.ports import DeviceRepository, DeviceClient

from usecases.get_device import GetDevice
from usecases.list_devices import ListDevices
from usecases.toggle_device import ToggleDevice
from usecases.set_online import SetOnline

from web.api import create_router


def build_repository() -> DeviceRepository:
    dsn = os.getenv("DATABASE_URL")

    if dsn:
        return PostgresDeviceRepository(dsn)

    return InMemoryDeviceRepository()

def build_device_client() -> DeviceClient:
    dsn = os.getenv("SIM_URL") # set SIM_URL to simulator url

    if dsn:
        return SimulatorDeviceClient(dsn)
    return TestDeviceClient()

def create_app() -> FastAPI:
    # Initialize repository
    repository = build_repository()

    # Initialize device client
    device_client = build_device_client()

    # Manage HTTP client lifecycle
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        yield
        await device_client.close()

    app = FastAPI(
        title="Devices service",
        lifespan=lifespan
    )

    # Initialize use cases
    list_devices = ListDevices(repository)
    get_device = GetDevice(repository)
    toggle_device = ToggleDevice(repository, device_client)
    set_online = SetOnline(repository)

    # Register API routes
    app.include_router(
        create_router(
            list_devices,
            get_device,
            toggle_device,
            set_online
        )
    )
    return app


app = create_app()




# import os

# from fastapi import FastAPI

# from adapters.repositories import (
#     InMemoryDeviceRepository,
#     PostgresDeviceRepository,
# )
# from adapters.clients import (
#     SimulatorDeviceClient
# )
# from domain.ports import DeviceRepository
# from usecases.get_device import GetDevice
# from usecases.list_devices import ListDevices
# from usecases.toggle_device import ToggleDevice
# from web.api import create_router



# def build_repository() -> DeviceRepository:
#     dsn = os.getenv("DATABASE_URL")
#     if dsn:
#         return PostgresDeviceRepository(dsn)
#     return InMemoryDeviceRepository()



# def create_app() -> FastAPI:
#     repository = build_repository()
#     app = FastAPI(title="Devices service")
#     app.include_router(
#         create_router(ListDevices(repository),GetDevice(repository),ToggleDevice(repository))
#     )
#     return app
