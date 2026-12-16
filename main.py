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
import asyncio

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

from infrastructure.nats_client import NatsClient
from infrastructure.outbox_publisher import OutboxPublisher


from web.api import create_router

import logging
logging.basicConfig(level=logging.INFO) #good for demo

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
    repository = build_repository()
    device_client = build_device_client()

    nats_client = None
    publisher_task = None
    outbox_publisher = None

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        nonlocal nats_client, publisher_task, outbox_publisher

        if isinstance(repository, PostgresDeviceRepository):
            nats_client = NatsClient()
            await nats_client.connect()

            outbox_publisher = OutboxPublisher(
                repository,
                nats_client
            )

            publisher_task = asyncio.create_task(
                outbox_publisher.start()
            )

        try:
            yield
        finally:
            if outbox_publisher:
                outbox_publisher.stop()

            if publisher_task:
                await publisher_task

            if nats_client:
                await nats_client.close()

            await device_client.close()

    app = FastAPI(
        title="Devices service",
        lifespan=lifespan
    )

    list_devices = ListDevices(repository)
    get_device = GetDevice(repository)
    toggle_device = ToggleDevice(repository, device_client)
    set_online = SetOnline(repository)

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
