

from datetime import datetime, timezone
import random


def generate_telemetry(timestamp=None):
    """
    Generate simulated drone telemetry.

    If a video-frame timestamp is provided,
    synchronize telemetry with that frame.
    """

    if timestamp is None:
        timestamp = datetime.now(timezone.utc).isoformat()

    telemetry = {
        "drone_id": "DRONE_001",
        "timestamp": timestamp,
        "latitude": round(
            26.1445 + random.uniform(-0.0005, 0.0005), 6
        ),
        "longitude": round(
            91.7362 + random.uniform(-0.0005, 0.0005), 6
        ),
        "altitude": round(random.uniform(0, 30), 2),
        "speed": round(random.uniform(0, 5), 2)
    }

    return telemetry


if __name__ == "__main__":

    print("========== DRONE TELEMETRY ==========")

    sample_telemetry = generate_telemetry()

    print(sample_telemetry)
