"""The measuring loop must survive failures and only blame the device for its own."""
import asyncio

from adapters.repositories import InMemoryDeviceRepository
from domain.entities import Device
from infrastructure.device_meter import DeviceMeter


def make_device(**changes) -> Device:
    device = Device(
        id=1, external_id=10, name="Heater", room=1,
        power_rating=2000.0, power_draw=2000.0, is_on=True, online=True,
    )
    return device.copy(**changes)


def make_repository(device: Device) -> InMemoryDeviceRepository:
    return InMemoryDeviceRepository({"devices": [device]})


class FakeClient:
    """Reports a fixed state, or raises if given an error."""

    def __init__(self, state=None, error=None):
        self.state = state
        self.error = error

    async def get_state(self, device):
        if self.error:
            raise self.error
        return self.state


class FakePublisher:
    def __init__(self, error=None):
        self.error = error
        self.events = []

    async def publish(self, event):
        if self.error:
            raise self.error
        self.events.append(event)


def test_publishes_measurement_of_device_that_is_on():
    publisher = FakePublisher()
    meter = DeviceMeter(make_repository(make_device()), FakeClient(make_device()), publisher)

    asyncio.run(meter.measure_all())

    assert [e["payload"]["data"]["value"] for e in publisher.events] == [2000.0]


def test_publishes_zero_for_device_that_is_off():
    device = make_device(is_on=False, power_draw=0.0)
    publisher = FakePublisher()

    asyncio.run(DeviceMeter(make_repository(device), FakeClient(device), publisher).measure_all())

    assert [e["payload"]["data"]["value"] for e in publisher.events] == [0.0]


def test_failed_publish_does_not_mark_device_offline():
    repository = make_repository(make_device())
    publisher = FakePublisher(error=ConnectionError("NATS is not connected"))

    asyncio.run(DeviceMeter(repository, FakeClient(make_device()), publisher).measure_all())

    assert repository.get(1).online is True


def test_unreachable_device_is_marked_offline():
    repository = make_repository(make_device())
    client = FakeClient(error=ConnectionError("device unreachable"))

    asyncio.run(DeviceMeter(repository, client, FakePublisher()).measure_all())

    assert repository.get(1).online is False


def test_offline_device_comes_back_online():
    repository = make_repository(make_device(online=False))

    asyncio.run(DeviceMeter(repository, FakeClient(make_device()), FakePublisher()).measure_all())

    assert repository.get(1).online is True


def test_loop_keeps_running_after_database_failure():
    class FlakyRepository(InMemoryDeviceRepository):
        calls = 0

        def list(self):
            self.calls += 1
            if self.calls == 1:
                raise ConnectionError("database is not ready")
            return super().list()

    publisher = FakePublisher()
    meter = DeviceMeter(
        FlakyRepository({"devices": [make_device()]}),
        FakeClient(make_device()), publisher, interval=0.01,
    )

    async def run_until_published():
        task = asyncio.create_task(meter.start())
        try:
            async with asyncio.timeout(2):
                while not publisher.events and not task.done():
                    await asyncio.sleep(0.01)
        finally:
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)

    asyncio.run(run_until_published())

    assert publisher.events


def test_hanging_device_does_not_delay_the_others():
    hanging, healthy = make_device(id=1), make_device(id=2)
    publisher = FakePublisher()

    class HangingClient:
        async def get_state(self, device):
            if device.id == hanging.id:
                await asyncio.Event().wait()  # never answers
            return device

    repository = InMemoryDeviceRepository({"devices": [hanging, healthy]})
    meter = DeviceMeter(repository, HangingClient(), publisher)

    async def run_briefly():
        task = asyncio.create_task(meter.measure_all())
        await asyncio.sleep(0.05)
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)

    asyncio.run(run_briefly())

    assert [e["payload"]["subject"] for e in publisher.events] == ["2"]
