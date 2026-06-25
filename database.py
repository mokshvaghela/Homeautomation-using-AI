"""
====================================================
database.py — SQLite Database Layer
====================================================
Handles all database operations:
  - Device state management
  - Sensor data storage
  - Activity log storage
  - Energy usage stats
====================================================
"""

import sqlite3
from datetime import datetime

DB_PATH = "home_automation.db"


# ---------------------------------------------------
# Connection Helper
# ---------------------------------------------------
def get_connection():
    """Return a new SQLite connection with row_factory."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Access columns by name
    return conn


# ---------------------------------------------------
# Database Initialization
# ---------------------------------------------------
def init_db():
    """
    Create all tables if they don't already exist.
    Also seeds default devices and sensors.
    """
    conn = get_connection()
    c = conn.cursor()

    # --- Devices Table ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS devices (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            name    TEXT NOT NULL,
            room    TEXT NOT NULL,
            type    TEXT NOT NULL,
            state   INTEGER DEFAULT 0,        -- 0=OFF, 1=ON
            mode    TEXT DEFAULT 'manual',    -- 'manual' or 'auto'
            updated TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # --- Sensors Table ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS sensors (
            id      INTEGER PRIMARY KEY AUTOINCREMENT,
            name    TEXT UNIQUE NOT NULL,
            value   REAL DEFAULT 0,
            unit    TEXT DEFAULT '',
            updated TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # --- Activity Logs Table ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS activity_logs (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            message   TEXT NOT NULL,
            timestamp TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # --- Energy Stats Table ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS energy_stats (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id   INTEGER,
            on_duration INTEGER DEFAULT 0,   -- seconds ON today
            date        TEXT DEFAULT (DATE('now'))
        )
    """)

    conn.commit()

    # Seed default devices (only if table is empty)
    c.execute("SELECT COUNT(*) FROM devices")
    if c.fetchone()[0] == 0:
        _seed_devices(c)
        conn.commit()

    # Seed sensors (only if table is empty)
    c.execute("SELECT COUNT(*) FROM sensors")
    if c.fetchone()[0] == 0:
        _seed_sensors(c)
        conn.commit()

    conn.close()
    print("[DB] Database initialized successfully.")


def _seed_devices(cursor):
    """Insert default simulated IoT devices."""
    devices = [
        ("Living Room Light",  "Living Room", "light",       0, "auto"),
        ("Bedroom Light",      "Bedroom",     "light",       0, "auto"),
        ("Kitchen Light",      "Kitchen",     "light",       0, "manual"),
        ("Living Room Fan",    "Living Room", "fan",         0, "auto"),
        ("Bedroom Fan",        "Bedroom",     "fan",         0, "auto"),
        ("Air Conditioner",    "Living Room", "ac",          0, "auto"),
        ("Main Door Lock",     "Entrance",    "door_lock",   1, "manual"),
        ("Garage Door",        "Garage",      "door_lock",   0, "manual"),
        ("Security Camera",    "Entrance",    "camera",      1, "auto"),
        ("Smart TV",           "Living Room", "appliance",   0, "manual"),
    ]
    cursor.executemany(
        "INSERT INTO devices (name, room, type, state, mode) VALUES (?,?,?,?,?)",
        devices
    )


def _seed_sensors(cursor):
    """Insert default simulated sensors."""
    sensors = [
        ("temperature", 24.5, "°C"),
        ("motion",       0.0, "detected"),
        ("humidity",    55.0, "%"),
        ("light_level", 45.0, "lux"),
    ]
    cursor.executemany(
        "INSERT INTO sensors (name, value, unit) VALUES (?,?,?)",
        sensors
    )


# ---------------------------------------------------
# Device Operations
# ---------------------------------------------------
def get_all_devices():
    """Return all devices as a list of dicts."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM devices ORDER BY room, name")
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_device_by_id(device_id):
    """Return a single device dict by ID."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM devices WHERE id = ?", (device_id,))
    row = c.fetchone()
    conn.close()
    return dict(row) if row else None


def get_devices_by_type(device_type):
    """Return all devices of a given type (e.g. 'fan', 'light')."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM devices WHERE type = ?", (device_type,))
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def update_device_state(device_id, state):
    """Update a device's ON/OFF state and timestamp."""
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "UPDATE devices SET state = ?, updated = ? WHERE id = ?",
        (state, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), device_id)
    )
    conn.commit()
    conn.close()


def update_device_mode(device_id, mode):
    """Switch device between 'manual' and 'auto' mode."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("UPDATE devices SET mode = ? WHERE id = ?", (mode, device_id))
    conn.commit()
    conn.close()


def count_active_devices():
    """Return how many devices are currently ON."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM devices WHERE state = 1")
    count = c.fetchone()[0]
    conn.close()
    return count


# ---------------------------------------------------
# Sensor Operations
# ---------------------------------------------------
def get_sensor_data():
    """Return all sensor readings as a list of dicts."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM sensors")
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_sensor_value(sensor_name):
    """Return the current numeric value of a named sensor."""
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT value FROM sensors WHERE name = ?", (sensor_name,))
    row = c.fetchone()
    conn.close()
    return row["value"] if row else None


def update_sensor(sensor_name, value):
    """Update a sensor's value and timestamp."""
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "UPDATE sensors SET value = ?, updated = ? WHERE name = ?",
        (value, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), sensor_name)
    )
    conn.commit()
    conn.close()


# ---------------------------------------------------
# Activity Log Operations
# ---------------------------------------------------
def add_log(message):
    """Insert a new log entry."""
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "INSERT INTO activity_logs (message, timestamp) VALUES (?, ?)",
        (message, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit()
    conn.close()


def get_activity_logs(limit=20):
    """Return the most recent `limit` log entries."""
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "SELECT * FROM activity_logs ORDER BY id DESC LIMIT ?",
        (limit,)
    )
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]


# ---------------------------------------------------
# Energy Stats Operations
# ---------------------------------------------------
def get_energy_stats():
    """
    Return energy-related statistics:
    - Total devices ON
    - Estimated wattage
    - Devices with most ON time today
    """
    devices = get_all_devices()
    on_count = sum(1 for d in devices if d["state"] == 1)

    # Simple wattage simulation per device type
    watt_map = {
        "light":     10,
        "fan":       60,
        "ac":       1500,
        "door_lock":  5,
        "camera":    10,
        "appliance": 150,
    }

    total_watts = sum(
        watt_map.get(d["type"], 20)
        for d in devices if d["state"] == 1
    )

    return {
        "devices_on": on_count,
        "total_devices": len(devices),
        "estimated_watts": total_watts,
        "estimated_kwh_per_hour": round(total_watts / 1000, 3),
        "device_breakdown": [
            {
                "name": d["name"],
                "state": d["state"],
                "watts": watt_map.get(d["type"], 20) if d["state"] == 1 else 0
            }
            for d in devices
        ]
    }
