

def analyze_frame(frame):
    """
    Analyze a simulated video frame and identify
    objects and activities.
    """

    description = frame["description"].lower()

    objects = []
    activities = []

    # Object detection
    if "ford f150" in description:
        objects.append("blue Ford F150")

    if "person" in description:
        objects.append("person")

    if "security guard" in description:
        objects.append("security guard")

    # Activity detection
    if "enters" in description or "enter" in description:
        activities.append("entry")

    if "exits" in description or "exit" in description:
        activities.append("exit")

    if "parked" in description:
        activities.append("parking")

    if "standing" in description:
        activities.append("standing")

    if "walking" in description:
        activities.append("walking")

    return {
        "frame_id": frame["frame_id"],
        "timestamp": frame["timestamp"],
        "description": frame["description"],
        "objects": objects,
        "activities": activities
    }


if __name__ == "__main__":
    from backend.simulation.video import generate_video_frames

    for frame in generate_video_frames():
        print(analyze_frame(frame))
