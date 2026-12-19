import json
import logging
from pathlib import Path

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.database.db import (
    initialize_database,
    get_connection,
    get_all_alerts,
    get_all_telemetry,
    search_frames_by_object,
    search_frames_by_time
)

from backend.agent.gemini_summary import generate_security_summary


# --------------------------------------------------
# LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

VIDEO_PATH = BASE_DIR / "data" / "sample_drone.mp4"

EXTRACTED_FRAMES_DIR = BASE_DIR / "data" / "extracted_frames"

EXTRACTED_FRAMES_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="Drone Security Analyst Agent",
    description="AI-powered drone security monitoring and event analysis system",
    version="1.0.0"
)


# --------------------------------------------------
# CORS CONFIGURATION
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://drone-security-analyst-agent-phi.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# --------------------------------------------------
# STATIC FRAME SERVING
# --------------------------------------------------

app.mount(
    "/extracted-frames",
    StaticFiles(directory=str(EXTRACTED_FRAMES_DIR)),
    name="extracted_frames"
)


# --------------------------------------------------
# HOME AND HEALTH
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Drone Security Analyst Agent is running!",
        "status": "online"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# --------------------------------------------------
# ACTUAL VIDEO ENDPOINT
# --------------------------------------------------

@app.get("/video")
def get_video():

    if not VIDEO_PATH.exists():
        raise HTTPException(
            status_code=404,
            detail="Drone video not found."
        )

    return FileResponse(
        path=str(VIDEO_PATH),
        media_type="video/mp4",
        filename="sample_drone.mp4"
    )


# --------------------------------------------------
# EXTRACTED VIDEO FRAMES
# --------------------------------------------------

@app.get("/video/frames")
def get_extracted_video_frames():

    if not EXTRACTED_FRAMES_DIR.exists():
        raise HTTPException(
            status_code=404,
            detail="Extracted frames directory not found."
        )

    image_files = sorted(
        EXTRACTED_FRAMES_DIR.glob("frame_*.jpg")
    )

    frames = []

    for index, image_path in enumerate(image_files):

        frame_id = index + 1
        timestamp_seconds = index * 2

        frames.append({
            "frame_id": frame_id,
            "timestamp_seconds": timestamp_seconds,
            "timestamp_ms": timestamp_seconds * 1000,
            "filename": image_path.name,
            "image_url": f"/extracted-frames/{image_path.name}"
        })

    return {
        "total_frames": len(frames),
        "frames": frames
    }


# --------------------------------------------------
# RUN SECURITY AGENT
# --------------------------------------------------

@app.post("/run-agent")
def run_agent():

    try:

        logger.info("Starting security agent...")

        from backend.agent.security_agent import run_security_agent

        logger.info("Security agent imported successfully.")

        run_security_agent()

        logger.info("Security agent execution completed.")

        alerts = get_all_alerts()

        return {
            "message": "Security analysis completed successfully",
            "total_alerts": len(alerts),
            "alerts": [
                {
                    "alert_id": row[0],
                    "alert_type": row[1],
                    "severity": row[2],
                    "message": row[3],
                    "frame_id": row[4],
                    "timestamp": row[5]
                }
                for row in alerts
            ]
        }

    except Exception:

        logger.exception("Security agent execution failed.")

        raise HTTPException(
            status_code=500,
            detail="Security agent execution failed. Check Render logs."
        )


# --------------------------------------------------
# AI SECURITY SUMMARY
# --------------------------------------------------

@app.get("/summary")
def get_summary():

    initialize_database()

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT frame_id, timestamp, description, objects, activities
        FROM video_frames
        ORDER BY frame_id
    """)

    rows = cursor.fetchall()
    connection.close()

    frames = [
        {
            "frame_id": row[0],
            "timestamp": row[1],
            "description": row[2],
            "objects": json.loads(row[3] or "[]"),
            "activities": json.loads(row[4] or "[]")
        }
        for row in rows
    ]

    alert_rows = get_all_alerts()

    alerts = [
        {
            "alert_id": row[0],
            "alert_type": row[1],
            "severity": row[2],
            "message": row[3],
            "frame_id": row[4],
            "timestamp": row[5]
        }
        for row in alert_rows
    ]

    if not frames:
        return {
            "message": "No analyzed frames found. Run the security agent first.",
            "summary": None
        }

    summary = generate_security_summary(frames, alerts)

    summary_type = (
        "fallback"
        if "Fallback Summary" in summary
        else "gemini"
    )

    return {
        "summary_type": summary_type,
        "total_frames": len(frames),
        "total_alerts": len(alerts),
        "summary": summary
    }


# --------------------------------------------------
# SECURITY ALERTS
# --------------------------------------------------

@app.get("/alerts")
def get_alerts():

    initialize_database()

    alerts = get_all_alerts()

    return {
        "total_alerts": len(alerts),
        "alerts": [
            {
                "alert_id": row[0],
                "alert_type": row[1],
                "severity": row[2],
                "message": row[3],
                "frame_id": row[4],
                "timestamp": row[5]
            }
            for row in alerts
        ]
    }


# --------------------------------------------------
# VIDEO FRAME RECORDS
# --------------------------------------------------

@app.get("/frames")
def get_frames():

    initialize_database()

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT frame_id, timestamp, description, objects, activities
        FROM video_frames
        ORDER BY frame_id
    """)

    rows = cursor.fetchall()
    connection.close()

    frames = []

    for row in rows:
        frames.append({
            "frame_id": row[0],
            "timestamp": row[1],
            "description": row[2],
            "objects": json.loads(row[3] or "[]"),
            "activities": json.loads(row[4] or "[]")
        })

    return {
        "total_frames": len(frames),
        "frames": frames
    }


# --------------------------------------------------
# DRONE TELEMETRY
# --------------------------------------------------

@app.get("/telemetry")
def get_telemetry():

    initialize_database()

    records = get_all_telemetry()

    telemetry = []

    for row in records:
        telemetry.append({
            "frame_id": row[0],
            "drone_id": row[1],
            "timestamp": row[2],
            "latitude": row[3],
            "longitude": row[4],
            "altitude": row[5],
            "speed": row[6]
        })

    return {
        "total_records": len(telemetry),
        "telemetry": telemetry
    }


# --------------------------------------------------
# SEMANTIC SEARCH
# --------------------------------------------------

@app.get("/search")
def search_events(q: str = Query(..., min_length=2)):

    from backend.database.vector_store import search_similar_frames

    results = search_similar_frames(q, n_results=3)

    return {
        "query": q,
        "total_results": len(results),
        "results": results
    }


# --------------------------------------------------
# OBJECT SEARCH
# --------------------------------------------------

@app.get("/search/object")
def search_object(name: str = Query(..., min_length=2)):

    initialize_database()

    rows = search_frames_by_object(name)

    return {
        "query": name,
        "total_results": len(rows),
        "results": [
            {
                "frame_id": row[0],
                "timestamp": row[1],
                "description": row[2],
                "objects": json.loads(row[3] or "[]"),
                "activities": json.loads(row[4] or "[]")
            }
            for row in rows
        ]
    }


# --------------------------------------------------
# TIME SEARCH
# --------------------------------------------------

@app.get("/search/time")
def search_time(timestamp: str = Query(..., min_length=4)):

    initialize_database()

    rows = search_frames_by_time(timestamp)

    return {
        "query": timestamp,
        "total_results": len(rows),
        "results": [
            {
                "frame_id": row[0],
                "timestamp": row[1],
                "description": row[2],
                "objects": json.loads(row[3] or "[]"),
                "activities": json.loads(row[4] or "[]")
            }
            for row in rows
        ]
    }
```
