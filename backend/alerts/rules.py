


from datetime import datetime


def evaluate_security_rules(frame):
    """
    Evaluate an analyzed video frame against security rules.
    Returns a list of generated alerts.
    """

    alerts = []

    description = frame["description"].lower()
    objects = frame["objects"]
    activities = frame["activities"]

    # Extract the local hour from the ISO timestamp.
    frame_time = datetime.fromisoformat(frame["timestamp"])
    is_midnight = frame_time.hour == 0

    # Rule 1: Person standing near the main gate at midnight
    if (
        "person" in objects
        and "standing" in activities
        and "main gate" in description
        and is_midnight
    ):
        alerts.append({
            "alert_type": "SUSPICIOUS_ACTIVITY",
            "severity": "HIGH",
            "message": "A person is standing near the main gate at midnight.",
            "frame_id": frame["frame_id"],
            "timestamp": frame["timestamp"]
        })

    # Rule 2: Vehicle entering the property
    if (
        "blue Ford F150" in objects
        and "entry" in activities
    ):
        alerts.append({
            "alert_type": "VEHICLE_ENTRY",
            "severity": "INFO",
            "message": "Blue Ford F150 entered through the main gate.",
            "frame_id": frame["frame_id"],
            "timestamp": frame["timestamp"]
        })

    return alerts


if __name__ == "__main__":

    sample_frame = {
        "frame_id": 5,
        "timestamp": "2026-12-19T00:05:00+05:30",
        "description": "A person is standing near the main gate.",
        "objects": ["person"],
        "activities": ["standing"]
    }

    generated_alerts = evaluate_security_rules(sample_frame)

    print("Generated Security Alerts:")

    for alert in generated_alerts:
        print(alert)
