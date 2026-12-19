


def generate_video_frames():
    """
    Generate simulated drone camera observations
    across a full day.

    All timestamps use Indian Standard Time (IST).
    """

    frames = [
        {
            "frame_id": 1,
            "timestamp": "2026-12-18T08:00:00+05:30",
            "description": "A blue Ford F150 pickup truck enters through the main gate."
        },
        {
            "frame_id": 2,
            "timestamp": "2026-12-18T08:10:00+05:30",
            "description": "The blue Ford F150 is parked near the warehouse."
        },
        {
            "frame_id": 3,
            "timestamp": "2026-12-18T14:30:00+05:30",
            "description": "A blue Ford F150 pickup truck enters through the main gate again."
        },
        {
            "frame_id": 4,
            "timestamp": "2026-12-18T15:00:00+05:30",
            "description": "A security guard is walking near the main gate."
        },
        {
            "frame_id": 5,
            "timestamp": "2026-12-19T00:05:00+05:30",
            "description": "A person is standing near the main gate at midnight."
        },
        {
            "frame_id": 6,
            "timestamp": "2026-12-19T00:20:00+05:30",
            "description": "The blue Ford F150 exits through the main gate."
        }
    ]

    return frames


if __name__ == "__main__":
    frames = generate_video_frames()

    for frame in frames:
        print(frame)
