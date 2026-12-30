"""Outer-ring adapters implementing the DeviceRepository port.

Two interchangeable implementations sit behind one port: an in-memory one
(used when DATABASE_URL is unset) and a PostgreSQL one. The use cases above
cannot tell which is in use -- that is the dependency rule at work.

`psycopg` is imported lazily, only when the PostgreSQL adapter is constructed,
so the in-memory path needs no database driver installed.
"""

from domain.entities import Device, Room
from domain.ports import DeviceRepository
import json
from datetime import datetime, timezone

# The same seed data the original single-file service kept in memory.
_SEED = {
    "devices": [
        Device(
            id=1,
            external_id=10,
            name="Living Room Light 1",
            room=1,
            power_rating=5.0,
            power_draw=0.0,
            is_on=False,
            online=True,
        ),
        Device(
            id=2,
            external_id=20,
            name="Heater",
            room=1,
            power_rating=2000.0,
            power_draw=0.0,
            is_on=False,
            online=True,
        ),
        Device(
            id=3,
            external_id=30,
            name="AC",
            room=1,
            power_rating=1500.0,
            power_draw=0.0,
            is_on=False,
            online=True,
        ),
        Device(
            id=4,
            external_id=40,
            name="Kitchen Light 1",
            room=2,
            power_rating=5.0,
            power_draw=0.0,
            is_on=False,
            online=True,
        ),
        Device(
            id=5,
            external_id=50,
            name="Kitchen Light 2",
            room=2,
            power_rating=5.0,
            power_draw=0.0,
            is_on=False,
            online=False,
        ),
        Device(
            id=6,
            external_id=60,
            name="Heater",
            room=2,
            power_rating=2000.0,
            power_draw=0.0,
            is_on=False,
            online=True,
        ),
        Device(
            id=7,
            external_id=70,
            name="Refrigerator",
            room=2,
            power_rating=1000.0,
            power_draw=1000.0,
            is_on=True,
            online=True,
        ),
        Device(
            id=8,
            external_id=80,
            name="Bedroom Light 1",
            room=3,
            power_rating=5.0,
            power_draw=0.0,
            is_on=False,
            online=True,
        ),
    ],
    "rooms": [
        Room(id=1, name="Living Room"),
        Room(id=2, name="Kitchen"),
        Room(id=3, name="Bedroom 1"),
    ],
}


class InMemoryDeviceRepository(DeviceRepository):
    def __init__(self, seed: list[Device] | None = None):
        data = _SEED if seed is None else seed
        self._devices = {r.id: r for r in data["devices"]}
        self._outbox = {}

    def list(self) -> list[Device]:
        return list(self._devices.values())

    def get(self, device_id: int) -> Device | None:
        return self._devices.get(device_id)

    def save(self, device: Device) -> None:
        if device is not None:
            self._devices[device.id] = device

    def save_with_event(self, device: Device, event: dict) -> None:
        self._devices[device.id] = device

        self._outbox[event["id"]] = {
            "id": event["id"],
            "subject": event["subject"],
            "payload": event["payload"],
            "created_at": datetime.now(timezone.utc),
            "published_at": None,
        }

    def get_unpublished_events(self) -> list[dict]:
        return [
            {
                "id": event["id"],
                "subject": event["subject"],
                "payload": event["payload"],
            }
            for event in self._outbox.values()
            if event["published_at"] is None
        ]

    def mark_event_published(self, event_id) -> None:
        if event_id in self._outbox:
            self._outbox[event_id]["published_at"] = datetime.now(timezone.utc)


class PostgresDeviceRepository(DeviceRepository):
    def __init__(self, dsn: str):
        import psycopg

        self._psycopg = psycopg
        self._dsn = dsn

    @staticmethod
    def _to_device(row) -> Device:
        rid, name, roomid, external_id, power, is_on, online, power_draw = row
        # NUMERIC columns arrive as Decimal, which cannot be written as JSON
        return Device(
            id=rid,
            external_id=int(external_id),
            name=name,
            room=roomid,
            power_rating=float(power),
            power_draw=float(power_draw),
            is_on=is_on,
            online=online,
        )

    def list(self) -> list[Device]:
        with self._psycopg.connect(self._dsn) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT id, name, room, external_id, power_rating, is_on, online, power_draw FROM devices ORDER BY id"
            )
            rows = cur.fetchall()
            return [self._to_device(row) for row in rows]

    def get(self, device_id: int) -> Device | None:
        with self._psycopg.connect(self._dsn) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT id, name, room, external_id, power_rating, is_on, online, power_draw FROM devices WHERE id = %s",
                (device_id,),
            )
            row = cur.fetchone()
            if row is None:
                return None
            return self._to_device(row)

    def save(self, device: Device) -> None:
        if device is not None:
            with self._psycopg.connect(self._dsn) as conn, conn.cursor() as cur:
                query = """
                    INSERT INTO devices (id, external_id, name, room, power_rating, power_draw, is_on, online)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (id) 
                    DO UPDATE SET 
                        is_on = EXCLUDED.is_on,
                        power_draw = EXCLUDED.power_draw,
                        online = EXCLUDED.online;
                """

                params = (
                    device.id,
                    device.external_id,
                    device.name,
                    device.room,
                    device.power_rating,
                    device.power_draw,
                    device.is_on,
                    device.online,
                )
                cur.execute(query, params)

    def save_with_event(self, device: Device, event: dict) -> None:
        with self._psycopg.connect(self._dsn) as conn:
            with conn.cursor() as cur:
                # Update device
                cur.execute(
                    """
                    UPDATE devices
                    SET
                        is_on = %s,
                        power_draw = %s,
                        online = %s
                    WHERE id = %s
                    """,
                    (device.is_on, device.power_draw, device.online, device.id),
                )

                if cur.rowcount != 1:
                    raise RuntimeError(f"Device {device.id} was not updated")

                # Insert event into outbox
                cur.execute(
                    """
                    INSERT INTO outbox (id, subject, payload)
                    VALUES (%s, %s, %s::jsonb)
                    """,
                    (event["id"], event["subject"], json.dumps(event["payload"])),
                )

    def get_unpublished_events(self) -> list[dict]:
        with self._psycopg.connect(self._dsn) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT id, subject, payload
                    FROM outbox
                    WHERE published_at IS NULL
                    ORDER BY created_at
                    LIMIT 100
                    """
                )

                rows = cur.fetchall()

                return [
                    {"id": row[0], "subject": row[1], "payload": row[2]} for row in rows
                ]

    def mark_event_published(self, event_id) -> None:
        with self._psycopg.connect(self._dsn) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE outbox
                    SET published_at = NOW()
                    WHERE id = %s
                    """,
                    (event_id,),
                )
