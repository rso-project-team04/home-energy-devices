"""Domain-level errors, independent of any transport (no HTTP status codes here)."""


class DeviceNotFound(Exception):
    pass

class DeviceOffline(Exception):
    pass

class RoomNotFound(Exception):
    pass

# general device exception
class DeviceException(Exception):
    pass

