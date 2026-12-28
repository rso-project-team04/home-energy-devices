from datetime import datetime, timezone
from uuid import uuid4



# class NatsEvent:
#     def __init__(self):
#         self.event_id = str(uuid4())


# sprememba stanja
# {
#   "specversion": "1.0",
#   "type": "si.rso.homeenergy.StanjeNapraveSpremenjeno.v1",
#   "source": "/device-service",
#   "id": "b2d4f6a8-1c3e-4a5b-9d7f-2e4c6a8b0d1f",
#   "time": "2026-12-02T07:30:00Z",
#   "subject": "grelnik-1",
#   "datacontenttype": "application/json",
#   "data": { "attribute": "on", "value": false, "unit": null, "trigger": "automation" }
# }
def create_device_state_event(device_id: int, state: bool) -> dict:
    event_id = str(uuid4())
    subject = f"device.{device_id}.state.on"

    return {
        "id": event_id,
        "subject": subject,
        "payload": {
            "specversion": "1.0",
            "id": event_id,
            "source": "/device-service",
            "type": "si.rso.homeenergy.StanjeNapraveSpremenjeno.v1",
            # CloudEvents subject is the device id (string), not the NATS subject
            "subject": str(device_id),
            "time": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "datacontenttype": "application/json",
            "data": {
                "attribute": "on",
                "value": state,
                "unit": None,
                "trigger": "user"
            }
        }
    }


# meritev:
# {
#   "specversion": "1.0",
#   "type": "si.rso.homeenergy.MeritevIzmerjena.v1",
#   "source": "/device-service",
#   "id": "6f1c2a9e-3b7d-4c51-9a0e-2d8f4b7c1e05",
#   "time": "2026-12-01T18:00:00Z",
#   "subject": "grelnik-1",
#   "datacontenttype": "application/json",
#   "data": { "metric": "power", "value": 1850, "unit": "W" }
# }
def create_device_measurement_event(device_id: int, power_draw: float) -> dict:
    event_id = str(uuid4())
    subject = f"telemetry.{device_id}.power"

    return {
        "id": event_id,
        "subject": subject,
        "payload": {
            "specversion": "1.0",
            "id": event_id,
            "source": "/device-service",
            "type": "si.rso.homeenergy.MeritevIzmerjena.v1",
            "subject": str(device_id),
            "time": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "datacontenttype": "application/json",
            "data": { "metric": "power", "value": power_draw, "unit": "W" }
        }
    }
