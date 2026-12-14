"""Outer-ring adapters implementing the DeviceRepository port.

Two interchangeable implementations sit behind one port: an in-memory one
(used when DATABASE_URL is unset) and a PostgreSQL one. The use cases above
cannot tell which is in use -- that is the dependency rule at work.

`psycopg` is imported lazily, only when the PostgreSQL adapter is constructed,
so the in-memory path needs no database driver installed.
"""
from domain.entities import Device, Room
from domain.ports import DeviceRepository

# The same seed data the original single-file service kept in memory.
_SEED = {
    "devices":[
        Device(id=1,name="Living Room Light 1",room=1,power_rating=5.0, power_draw=0.0,is_on=False, online=True),
        Device(id=2,name="Heater",room=1,power_rating=2000.0, power_draw=0.0,is_on=False, online=True),
        Device(id=3,name= "AC",room=1,power_rating=1500.0, power_draw=0.0,is_on=False, online=True),

        Device(id=4,name="Kitchen Light 1",room=2,power_rating=5.0, power_draw=0.0,is_on=False, online=True),
        Device(id=5,name="Kitchen Light 2",room=2,power_rating=5.0, power_draw=0.0,is_on=False, online=False),
        Device(id=6,name="Heater",room=2,power_rating=2000.0, power_draw=0.0,is_on=False, online=True),
        Device(id=7,name="Refrigerator",room=2,power_rating=1000.0, power_draw=1000.0,is_on=True, online=True),
        
        Device(id=8,name="Bedroom Light 1",room=3,power_rating=5.0, power_draw=0.0,is_on=False, online=True),
    ],
    "rooms":[
        Room(id=1, name="Living Room"),
        Room(id=2, name="Kitchen"),
        Room(id=3, name="Bedroom 1")
    ]
}

class InMemoryDeviceRepository(DeviceRepository):
    def __init__(self, seed: list[Device] | None = None):
        data = _SEED if seed is None else seed
        self._devices = {r.id: r for r in data["devices"]}

    def list(self) -> list[Device]:
        return list(self._devices.values())

    def get(self, device_id: int) -> Device | None:
        return self._devices.get(device_id)

    def toggle_on_off(self, device_id: int) -> Device | None:
        device = self._devices.get(device_id)
        if device is None or not device.online:
            return None
        if device.is_on:
            device = Device(
                id=device.id,
                name=device.name,
                room=device.room,
                power_rating=device.power_rating,
                power_draw=0.0,
                is_on=False,
                online=device.online,
            )
        else:
            device = Device(
                id=device.id,
                name=device.name,
                room=device.room,
                power_rating=device.power_rating,
                power_draw=device.power_rating,
                is_on=True,
                online=device.online,
            )
        self._devices[device_id] = device
        return device
        
class PostgresDeviceRepository(DeviceRepository):
    def __init__(self, dsn: str):
        import psycopg

        self._psycopg = psycopg
        self._dsn = dsn

    def list(self) -> list[Device]:
        with self._psycopg.connect(self._dsn) as conn, conn.cursor() as cur:
            cur.execute("SELECT id, name, room, power_rating, is_on, online, power_draw FROM devices ORDER BY id")
            rows = cur.fetchall()
            return [Device(rid, name, roomid,power, power_draw,is_on, online) for rid, name, roomid, power, is_on, online, power_draw in rows]

    def get(self, device_id: int) -> Device | None:
        with self._psycopg.connect(self._dsn) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT id, name, room, power_rating, is_on, online, power_draw FROM devices WHERE id = %s", (device_id,)
            )
            row = cur.fetchone()
            if row is None:
                return None
            rid, name, roomid, power, is_on, online, power_draw = row
            return Device(rid, name, roomid,power, power_draw,is_on, online)

    def toggle_on_off(self, device_id: int) -> Device | None:
        with self._psycopg.connect(self._dsn) as conn, conn.cursor() as cur:
            cur.execute(
                "SELECT id, name, room, power_rating, is_on, online, power_draw FROM devices WHERE id = %s", (device_id,)
            )
            row = cur.fetchone()
            if row is None:
                return None
            rid, name, roomid, power_rating, is_on, online, power_draw = row
            if not online:
                return None
            new_is_on, new_power_draw = False,0.0
            update_sql = "UPDATE devices SET is_on=%s, power_draw=%s WHERE id = %s"
            if is_on:
                cur.execute(
                    update_sql, (False,0.0,device_id)
                )
            else:
                new_is_on = True
                new_power_draw = power_rating
                cur.execute(
                    update_sql, (True,power_rating,device_id)
                )
            return Device(
                id=rid,
                name=name,
                room=roomid,
                power_rating=power_rating,
                power_draw=new_power_draw,
                is_on=new_is_on,
                online=online
            )
       

