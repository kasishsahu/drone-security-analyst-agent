
from backend.simulation.video import generate_video_frames
from backend.vision.analyzer import analyze_frame
from backend.alerts.rules import evaluate_security_rules


def test_blue_ford_f150_enters_twice():

    frames = generate_video_frames()

    analyzed_frames = [
        analyze_frame(frame)
        for frame in frames
    ]

    vehicle_entries = [
        frame for frame in analyzed_frames
        if (
            "blue Ford F150" in frame["objects"]
            and "entry" in frame["activities"]
        )
    ]

    assert len(vehicle_entries) == 2


def test_midnight_person_triggers_high_alert():

    frames = generate_video_frames()

    analyzed_frames = [
        analyze_frame(frame)
        for frame in frames
    ]

    all_alerts = []

    for frame in analyzed_frames:
        alerts = evaluate_security_rules(frame)
        all_alerts.extend(alerts)

    suspicious_alerts = [
        alert for alert in all_alerts
        if (
            alert["alert_type"] == "SUSPICIOUS_ACTIVITY"
            and alert["severity"] == "HIGH"
        )
    ]

    assert len(suspicious_alerts) == 1

    assert suspicious_alerts[0]["frame_id"] == 5


def test_all_six_video_frames_are_processed():

    frames = generate_video_frames()

    analyzed_frames = [
        analyze_frame(frame)
        for frame in frames
    ]

    assert len(analyzed_frames) == 6


def test_midnight_alert_has_correct_timestamp():

    frames = generate_video_frames()

    analyzed_frames = [
        analyze_frame(frame)
        for frame in frames
    ]

    midnight_frame = next(
        frame for frame in analyzed_frames
        if frame["frame_id"] == 5
    )

    alerts = evaluate_security_rules(midnight_frame)

    assert len(alerts) == 1

    assert alerts[0]["timestamp"] == "2026-12-19T00:05:00+05:30"
