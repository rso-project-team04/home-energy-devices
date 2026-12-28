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
from usecases.set_online import SetOnline
from usecases.turn_on_device import TurnOnDevice
from usecases.turn_off_device import TurnOffDevice

from infrastructure.nats_client import NatsClient
from infrastructure.device_meter import DeviceMeter
from infrastructure.measurement_publisher import NatsMeasurementPublisher
from infrastructure.outbox_publisher import OutboxPublisher


from web.api import create_router

import logging
logging.basicConfig(level=logging.INFO) #good for demo
logger = logging.getLogger(__name__)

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

    meter_task = None
    device_meter = None

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        nonlocal nats_client
        nonlocal publisher_task
        nonlocal outbox_publisher
        nonlocal meter_task
        nonlocal device_meter

        nats_url = os.getenv("NATS_URL")

        if nats_url:
            nats_client = NatsClient()

            outbox_publisher = OutboxPublisher(
                repository,
                nats_client
            )

            publisher_task = asyncio.create_task(
                outbox_publisher.start(),
                name="outbox-publisher"
            )

            measurement_publisher = NatsMeasurementPublisher(
                nats_client
            )

            device_meter = DeviceMeter(
                repository,
                device_client,
                measurement_publisher,
                interval=5
            )

            meter_task = asyncio.create_task(
                device_meter.start(),
                name="device-meter"
            )

        logger.info("Devices service started")

        try:
            yield

        finally:
            logger.info("Shutting down devices service...")

            # Stop the meter
            if device_meter:
                device_meter.stop()

            if meter_task and not meter_task.done():
                meter_task.cancel()

                try:
                    await meter_task
                except asyncio.CancelledError:
                    pass

            # Stop outbox publisher
            if outbox_publisher:
                outbox_publisher.stop()

            if publisher_task and not publisher_task.done():
                publisher_task.cancel()

                try:
                    await publisher_task
                except asyncio.CancelledError:
                    pass

            # Close NATS connection
            if nats_client:
                await nats_client.close()

            # Close device client
            await device_client.close()

            logger.info("Devices service stopped")

    app = FastAPI(
        title="Devices service",
        lifespan=lifespan
    )

    list_devices = ListDevices(repository)
    get_device = GetDevice(repository)
    turn_on = TurnOnDevice(repository, device_client)
    turn_off = TurnOffDevice(repository, device_client)
    set_online = SetOnline(repository)

    app.include_router(
        create_router(
            list_devices,
            get_device,
            turn_on,
            turn_off,
            set_online
        )
    )

    return app

# def create_app() -> FastAPI:
#     repository = build_repository()
#     device_client = build_device_client()

#     nats_client = None
#     publisher_task = None
#     outbox_publisher = None
    
#     meter_task = None
#     device_meter = None

#     @asynccontextmanager
#     async def lifespan(app: FastAPI):
#         nonlocal nats_client, publisher_task, outbox_publisher

#         # if nats is specified - use it
#         nats_url = os.getenv("NATS_URL")
#         if nats_url:
#             nats_client = NatsClient()

#             outbox_publisher = OutboxPublisher(
#                 repository,
#                 nats_client
#             )

#             publisher_task = asyncio.create_task(
#                 outbox_publisher.start(),
#                 name="outbox-publisher"
#             )

#         logger.info("Devices service started")

#         try:
#             yield

#         finally:
#             logger.info("Shutting down devices service...")

#             # 1. Signal publisher to stop.
#             if outbox_publisher:
#                 outbox_publisher.stop()

#             # 2. Cancel the task if it hasn't finished.
#             if publisher_task and not publisher_task.done():
#                 publisher_task.cancel()

#                 try:
#                     await asyncio.wait_for(
#                         publisher_task,
#                         timeout=5
#                     )
#                 except asyncio.CancelledError:
#                     pass
#                 except asyncio.TimeoutError:
#                     logger.warning(
#                         "Outbox publisher did not stop within 5 seconds"
#                     )

#             # 3. Close NATS connection.
#             if nats_client:
#                 try:
#                     await asyncio.wait_for(
#                         nats_client.close(),
#                         timeout=5
#                     )
#                 except Exception:
#                     logger.exception("Error closing NATS connection")

#             # 4. Close device client.
#             await device_client.close()

#             logger.info("Devices service stopped")


#     app = FastAPI(
#         title="Devices service",
#         lifespan=lifespan
#     )

#     list_devices = ListDevices(repository)
#     get_device = GetDevice(repository)
#     toggle_device = ToggleDevice(repository, device_client)
#     set_online = SetOnline(repository)

#     app.include_router(
#         create_router(
#             list_devices,
#             get_device,
#             toggle_device,
#             set_online
#         )
#     )

#     return app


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
