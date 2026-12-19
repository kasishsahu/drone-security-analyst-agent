
import sqlite3
import json

DB_PATH = "data/drone_security.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    connection = get_connection()
    cursor = connection.cursor()

    # Table 1: Store analyzed video frames
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS video_frames (
            frame_id INTEGER PRIMARY KEY,
            timestamp TEXT NOT NULL,
            description TEXT NOT NULL,
            objects TEXT,
            activities TEXT
        )
    """)

    # Table 2: Store security alerts
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS security_alerts (
            alert_id INTEGER PRIMARY KEY AUTOINCREMENT,
            alert_type TEXT NOT NULL,
            severity TEXT NOT NULL,
            message TEXT NOT NULL,
            frame_id INTEGER,
            timestamp TEXT NOT NULL
        )
    """)

    # Table 3: Store drone telemetry
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS drone_telemetry (
            telemetry_id INTEGER PRIMARY KEY AUTOINCREMENT,
            frame_id INTEGER NOT NULL UNIQUE,
            drone_id TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            latitude REAL NOT NULL,
            longitude REAL NOT NULL,
            altitude REAL NOT NULL,
            speed REAL NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def save_frame(frame):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO video_frames
        (frame_id, timestamp, description, objects, activities)
        VALUES (?, ?, ?, ?, ?)
    """, (
        frame["frame_id"],
        frame["timestamp"],
        frame["description"],
        json.dumps(frame["objects"]),
        json.dumps(frame["activities"])
    ))

    connection.commit()
    connection.close()


def save_telemetry(telemetry, frame_id):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR REPLACE INTO drone_telemetry
        (frame_id, drone_id, timestamp, latitude,
         longitude, altitude, speed)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        frame_id,
        telemetry["drone_id"],
        telemetry["timestamp"],
        telemetry["latitude"],
        telemetry["longitude"],
        telemetry["altitude"],
        telemetry["speed"]
    ))

    connection.commit()
    connection.close()


def save_alert(alert):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO security_alerts
        (alert_type, severity, message, frame_id, timestamp)
        VALUES (?, ?, ?, ?, ?)
    """, (
        alert["alert_type"],
        alert["severity"],
        alert["message"],
        alert["frame_id"],
        alert["timestamp"]
    ))

    connection.commit()
    connection.close()


def search_frames_by_object(object_name):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT frame_id, timestamp, description, objects, activities
        FROM video_frames
        WHERE objects LIKE ?
    """, (f'%"{object_name}"%',))

    rows = cursor.fetchall()
    connection.close()

    return rows


def search_frames_by_time(timestamp):
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT frame_id, timestamp, description, objects, activities
        FROM video_frames
        WHERE timestamp LIKE ?
    """, (f"%{timestamp}%",))

    rows = cursor.fetchall()
    connection.close()

    return rows


def get_all_alerts():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM security_alerts
        ORDER BY alert_id DESC
    """)

    rows = cursor.fetchall()
    connection.close()

    return rows


def get_all_telemetry():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT frame_id, drone_id, timestamp, latitude,
               longitude, altitude, speed
        FROM drone_telemetry
        ORDER BY frame_id
    """)

    rows = cursor.fetchall()
    connection.close()

    return rows


if __name__ == "__main__":
    initialize_database()

    print("Database initialized successfully!")

    print("\nSearching for blue Ford F150:")
    results = search_frames_by_object("blue Ford F150")

    for row in results:
        print(row)

    print("\nSearching by date:")
    results = search_frames_by_time("2026-12-18")

    for row in results:
        print(row)

    print("\nStored security alerts:")
    alerts = get_all_alerts()

    for alert in alerts:
        print(alert)

    print("\nStored drone telemetry:")
    telemetry_records = get_all_telemetry()

    for record in telemetry_records:
        print(record)
