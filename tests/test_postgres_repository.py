"""PostgreSQL returns NUMERIC columns as Decimal, which json.dumps rejects."""
import json
from dataclasses import asdict
from decimal import Decimal
from unittest.mock import MagicMock

from adapters.repositories import PostgresDeviceRepository

# Column order of the SELECT: id, name, room, external_id, power_rating, is_on, online, power_draw
ROW = (7, "Refrigerator", 10, Decimal("70"), Decimal("1000.00"), True, True, Decimal("950.50"))


def make_repository() -> PostgresDeviceRepository:
    repository = PostgresDeviceRepository("postgresql://unused")
    repository._psycopg = MagicMock()
    connection = repository._psycopg.connect.return_value.__enter__.return_value
    cursor = connection.cursor.return_value.__enter__.return_value
    cursor.fetchone.return_value = ROW
    cursor.fetchall.return_value = [ROW]
    return repository


def test_devices_can_be_written_as_json():
    repository = make_repository()

    for device in [repository.get(7), *repository.list()]:
        assert device.external_id == 70
        assert device.power_rating == 1000.0
        assert device.power_draw == 950.5
        json.dumps(asdict(device))
