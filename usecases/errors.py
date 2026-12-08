"""Domain-level errors, independent of any transport (no HTTP status codes here)."""


class DeviceNotFound(Exception):
    pass

class RoomNotFound(Exception):
    pass

