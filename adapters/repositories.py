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
        Device(1,"Living Room Light 1",1,5.0,False),
        Device(2,"Heater",1,2000.0,False),
        Device(3, "AC",1,1500.0,False),

        Device(4,"Kitchen Light 1",2,5.0,False),
        Device(5,"Kitchen Light 1",2,5.0,False),
        Device(6,"Heater",2,2000.0,False),
        Device(7,"Refrigerator",2,1000.0,True),
        
        Device(8,"Bedroom Light 1",3,5.0,False),
    ],
    "rooms":[
        Room(id=1, name="Living Room"),
        Room(id=2, name="Kitchen"),
        Room(id=3, name="Bedroom 1")
    ]
}
# _SEED = [
#     Room(
#         id=1,
#         name="Living Room",
#         devices=[
#             Device(1,"Living Room Light 1",5.0,False),
#             Device(2,"Heater",2000.0,False),
#             Device(3, "AC",1500.0,False)
#         ]
#     ),
#     Room(
#         id=2,
#         name="Kitchen",
#         devices=[
#             Device(4,"Kitchen Light 1",5.0,False),
#             Device(5,"Kitchen Light 1",5.0,False),
#             Device(6,"Heater",2000.0,False),
#             Device(7,"Refrigerator",1000.0,True),
#         ]
#     ),
#     Room(
#         id=3,
#         name="Bedroom 1",
#         devices=[
#             Device(8,"Bedroom Light 1",5.0,False),
#         ]
#     ),
# ]
# # The same seed data the original single-file service kept in memory.
# _SEED = [
#     Restaurant(1, "Pizza Corner", [
#         MenuItem(1, "Margherita", 8.5),
#         MenuItem(2, "Prosciutto e funghi", 10.0),
#     ]),
#     Restaurant(2, "Burger Shed", [
#         MenuItem(1, "Cheeseburger", 9.0),
#         MenuItem(2, "Veggie burger", 8.5),
#     ]),
#     Restaurant(3, "Noodle Bar", [
#         MenuItem(1, "Pad thai", 11.0),
#         MenuItem(2, "Ramen", 12.5),
#     ]),
# ]

class InMemoryDeviceRepository(DeviceRepository):
    def __init__(self, seed: list[Device] | None = None):
        data = _SEED if seed is None else seed
        self._devices = {r.id: r for r in data["devices"]}

    def list(self) -> list[Device]:
        return list(self._devices.values())

    def get(self, device_id: int) -> Device | None:
        return self._devices.get(device_id)
        

# TODO
class PostgresDeviceRepository(DeviceRepository):
    def __init__(self, dsn: str):
        import psycopg

        self._psycopg = psycopg
        self._dsn = dsn

    def _menu(self, cur, device_id: int) -> list[MenuItem]:
        return []
        # cur.execute(
        #     "SELECT id, name, price FROM menu_items "
        #     "WHERE device_id = %s ORDER BY id",
        #     (device_id,),
        # )
        # return [MenuItem(i, n, float(p)) for i, n, p in cur.fetchall()]

    def list(self) -> list[Device]:
        return []
        # with self._psycopg.connect(self._dsn) as conn, conn.cursor() as cur:
        #     cur.execute("SELECT id, name FROM restaurants ORDER BY id")
        #     rows = cur.fetchall()
        #     return [Device(rid, name, self._menu(cur, rid)) for rid, name in rows]

    def get(self, device_id: int) -> Device | None:
        return None
        # with self._psycopg.connect(self._dsn) as conn, conn.cursor() as cur:
        #     cur.execute(
        #         "SELECT id, name FROM restaurants WHERE id = %s", (device_id,)
        #     )
        #     row = cur.fetchone()
        #     if row is None:
        #         return None
        #     rid, name = row
        #     return Device(rid, name, self._menu(cur, rid))
