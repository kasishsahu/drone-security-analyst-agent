
import os

from backend.simulation.video import generate_video_frames
from backend.simulation.telemetry import generate_telemetry
from backend.vision.analyzer import analyze_frame

from backend.database.db import (
    initialize_database,
    save_frame,
    save_alert,
    save_telemetry,
    get_connection
)

from backend.alerts.rules import evaluate_security_rules
from backend.agent.gemini_summary import generate_security_summary


# Enable vector search locally by default.
# Set ENABLE_VECTOR_SEARCH=false on Render to reduce memory usage.
ENABLE_VECTOR_SEARCH = (
    os.getenv("ENABLE_VECTOR_SEARCH", "true").lower() == "true"
)


def run_security_agent():

    initialize_database()

    # Clear previous demo records
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("DELETE FROM video_frames")
    cursor.execute("DELETE FROM security_alerts")
    cursor.execute("DELETE FROM drone_telemetry")

    connection.commit()
    connection.close()

    frames = generate_video_frames()

    all_alerts = []
    analyzed_frames = []
    telemetry_records = []

    vehicle_entry_count = 0

    # Process every simulated video frame
    for frame in frames:

        telemetry = generate_telemetry(
            timestamp=frame["timestamp"]
        )

        telemetry_records.append(telemetry)

        save_telemetry(telemetry, frame["frame_id"])

        analyzed_frame = analyze_frame(frame)

        analyzed_frame["telemetry"] = telemetry

        analyzed_frames.append(analyzed_frame)

        save_frame(analyzed_frame)

        if (
            "blue Ford F150" in analyzed_frame["objects"]
            and "entry" in analyzed_frame["activities"]
        ):
            vehicle_entry_count += 1

        alerts = evaluate_security_rules(analyzed_frame)

        for alert in alerts:
            save_alert(alert)

        all_alerts.extend(alerts)

    # Index frames only when vector search is enabled
    if ENABLE_VECTOR_SEARCH:
        print("\nIndexing frames in ChromaDB...")
        from backend.database.vector_store import index_video_frames
        index_video_frames()
    else:
        print("\nVector search disabled. Skipping ChromaDB indexing.")

    # Print security report
    print("\n========== SECURITY AGENT REPORT ==========")

    print(f"Total frames processed: {len(frames)}")
    print(f"Total telemetry records: {len(telemetry_records)}")
    print(f"Blue Ford F150 entries: {vehicle_entry_count}")
    print(f"Total alerts generated: {len(all_alerts)}")

    print("\n========== DRONE TELEMETRY ==========")

    for telemetry in telemetry_records:
        print(telemetry)

    print("\n========== ALERTS ==========")

    for alert in all_alerts:
        print(alert)

    # Generate Gemini AI summary
    print("\n========== AI-GENERATED SECURITY SUMMARY ==========")

    summary = generate_security_summary(
        analyzed_frames,
        all_alerts
    )

    print(summary)


def ask_security_agent(question):

    if not ENABLE_VECTOR_SEARCH:
        print("Vector search is disabled.")
        return

    from backend.database.vector_store import search_similar_frames

    print(f"\nSecurity question: {question}")

    matching_frames = search_similar_frames(
        question,
        n_results=3
    )

    print("\nRelevant video frames:")

    if not matching_frames:
        print("No matching frames found.")
        return

    for frame in matching_frames:
        print(frame)


if __name__ == "__main__":

    run_security_agent()

    if ENABLE_VECTOR_SEARCH:
        print("\n========== SECURITY AGENT SEARCH ==========")

        ask_security_agent(
            "Was anyone standing near the gate at night?"
        )
