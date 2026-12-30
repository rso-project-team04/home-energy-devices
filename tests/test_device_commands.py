"""A command the device rejected must not be saved or announced as successful."""
import asyncio

import httpx
import pytest

from adapters.clients import SimulatorDeviceClient
from adapters.repositories import InMemoryDeviceRepository
from usecases.errors import DeviceException
from usecases.turn_off_device import TurnOffDevice
from usecases.turn_on_device import TurnOnDevice

LIGHT_OFF = 1   # ids from the seed data
FRIDGE_ON = 7


def simulator(status_code: int) -> SimulatorDeviceClient:
    client = SimulatorDeviceClient("http://simulator")
    client.client = httpx.AsyncClient(
        base_url="http://simulator",
        transport=httpx.MockTransport(lambda request: httpx.Response(status_code)),
    )
    return client


@pytest.mark.parametrize("status_code", [404, 500])
@pytest.mark.parametrize("use_case, device_id", [(TurnOnDevice, LIGHT_OFF), (TurnOffDevice, FRIDGE_ON)])
def test_rejected_command_changes_nothing(use_case, device_id, status_code):
    repository = InMemoryDeviceRepository()
    before = repository.get(device_id)

    with pytest.raises(DeviceException):
        asyncio.run(use_case(repository, simulator(status_code))(device_id))

    assert repository.get(device_id) == before
    assert repository.get_unpublished_events() == []


def test_accepted_command_is_saved_with_event():
    repository = InMemoryDeviceRepository()

    asyncio.run(TurnOnDevice(repository, simulator(200))(LIGHT_OFF))

    assert repository.get(LIGHT_OFF).is_on is True
    assert len(repository.get_unpublished_events()) == 1
