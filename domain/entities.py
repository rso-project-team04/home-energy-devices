"""Domain entities: plain data, no framework or database imports.

This is the innermost layer of the onion. Nothing here knows about FastAPI,
HTTP or PostgreSQL.
"""
from dataclasses import dataclass, replace
from typing import Any, Self

# helper (super-)class: it allows copying with different names
# (WARNING: this only creates a shallow copy)
class CopyableDC:
    def copy(self, **changes: Any) -> Self:
        return replace(self, **changes)


# @dataclass(frozen=True)
# class MenuItem:
#     id: int
#     name: str
#     price: float


# @dataclass(frozen=True)
# class Restaurant:
#     id: int
#     name: str
#     menu: list[MenuItem]

@dataclass(frozen=True)
class Room(CopyableDC):
    id: int
    name: str

@dataclass(frozen=True)
class Device(CopyableDC):
    id: int # persistence device id
    external_id: int # actual device id
    name: str
    room: int
    power_rating: float # watts
    power_draw: float # watt
    is_on: bool
    online: bool

