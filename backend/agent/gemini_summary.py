
import os

from dotenv import load_dotenv
from google import genai


load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=API_KEY) if API_KEY else None


def generate_fallback_summary(frames, alerts):
    """Generate a report without calling an external AI API."""

    vehicle_entries = sum(
        1 for frame in frames
        if "blue Ford F150" in frame["objects"]
        and "entry" in frame["activities"]
    )

    suspicious_alerts = [
        alert for alert in alerts
        if alert["severity"] == "HIGH"
    ]

    report = [
        "DRONE SECURITY REPORT (Fallback Summary)",
        f"Total frames analyzed: {len(frames)}",
        f"Blue Ford F150 entries: {vehicle_entries}",
        f"Total security alerts: {len(alerts)}",
        "",
        "Suspicious activities:"
    ]

    if suspicious_alerts:
        for alert in suspicious_alerts:
            report.append(
                f"- {alert['message']} "
                f"Timestamp: {alert['timestamp']}"
            )
    else:
        report.append("- No high-severity alerts detected.")

    report.extend([
        "",
        "Recommendation:",
        "Review high-severity alerts and verify the relevant "
        "video footage and access-control records."
    ])

    return "\n".join(report)


def generate_security_summary(frames, alerts):
    """Generate a Gemini summary, with a fallback if unavailable."""

    if client is None:
        print("Gemini API key unavailable. Using fallback.")
        return generate_fallback_summary(frames, alerts)

    event_details = [
        f"{frame['timestamp']}: {frame['description']}"
        for frame in frames
    ]

    alert_details = [
        f"{alert['severity']}: {alert['message']}"
        for alert in alerts
    ]

    prompt = f"""
    You are a professional drone security analyst.

    Analyze the following recorded video observations:

    {chr(10).join(event_details)}

    Security alerts:
    {chr(10).join(alert_details)}

    IMPORTANT ANALYSIS RULES:

    1. Report only facts directly supported by the observations.
    2. Video frames are discrete samples, not continuous tracking.
    3. Never claim that a vehicle or person remained at a
       location between two observations.
    4. Distinguish observed events from possible inferences.
    5. Do not invent identities, intentions, or events.
    6. If evidence is insufficient, explicitly state that.

    Write a concise security report covering:

    1. Important observed activities.
    2. Vehicle entry and exit events.
    3. Suspicious activities and their timestamps.
    4. Recommended security actions.

    Use clear professional language.
    """

    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        if response.text:
            return response.text

        raise ValueError("Gemini returned an empty response.")

    except Exception as error:
        print(f"\nGemini unavailable: {error}")
        print("Generating fallback security report...")

        return generate_fallback_summary(frames, alerts)


if __name__ == "__main__":

    from backend.simulation.video import generate_video_frames
    from backend.vision.analyzer import analyze_frame
    from backend.alerts.rules import evaluate_security_rules

    frames = [
        analyze_frame(frame)
        for frame in generate_video_frames()
    ]

    alerts = []

    for frame in frames:
        alerts.extend(evaluate_security_rules(frame))

    print("\n========== SECURITY SUMMARY ==========")
    print(generate_security_summary(frames, alerts))
