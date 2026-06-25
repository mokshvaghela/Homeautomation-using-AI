"""
====================================================
Home Automation Using AI - Main Flask Application
====================================================
College  : A. Y. Dadabhai Technical Institute
Team     : Vaghela Moksh, Parmar Jeet, Rathod Priyam,
           Shravan Jaydeep, Patel Veer
====================================================
"""

from flask import Flask, jsonify, render_template, request
from database import (
    init_db, get_all_devices, update_device_state,
    get_activity_logs, add_log, get_sensor_data,
    update_sensor, get_energy_stats
)
from ai_engine import AIEngine
import threading
import time
import random

# ---------------------------------------------------
# Flask App Initialization
# ---------------------------------------------------
app = Flask(__name__)

# Create the AI engine instance
ai = AIEngine()

# ---------------------------------------------------
# Initialize database on startup
# ---------------------------------------------------
init_db()

# ---------------------------------------------------
# Background thread: simulates sensor readings and
# applies AI automation every 10 seconds
# ---------------------------------------------------
def simulate_sensors():
    """
    Runs in background. Generates random sensor values
    (temperature, motion) and triggers AI decisions.
    """
    while True:
        time.sleep(10)  # Run every 10 seconds

        # Simulate temperature between 18°C and 40°C
        temp = round(random.uniform(18.0, 40.0), 1)
        update_sensor("temperature", temp)

        # Simulate motion: 1 = detected, 0 = none
        motion = random.choice([0, 0, 1])  # 33% chance of motion
        update_sensor("motion", motion)

        # Let the AI engine make automation decisions
        ai.run_automation()


# Start the background simulation thread
sensor_thread = threading.Thread(target=simulate_sensors, daemon=True)
sensor_thread.start()


# ---------------------------------------------------
# ROUTES
# ---------------------------------------------------

@app.route("/")
def index():
    """Serve the main dashboard page."""
    return render_template("index.html")


@app.route("/api/devices", methods=["GET"])
def get_devices():
    """Return all device states as JSON."""
    devices = get_all_devices()
    return jsonify(devices)


@app.route("/api/device/toggle", methods=["POST"])
def toggle_device():
    """
    Toggle a device ON/OFF manually.
    Expects JSON: { "device_id": <int>, "state": <0 or 1> }
    """
    data = request.get_json()
    device_id = data.get("device_id")
    new_state = data.get("state")

    if device_id is None or new_state is None:
        return jsonify({"error": "Missing device_id or state"}), 400

    update_device_state(device_id, new_state)
    add_log(f"Manual toggle: Device ID {device_id} set to {'ON' if new_state else 'OFF'}")

    return jsonify({"success": True, "device_id": device_id, "state": new_state})


@app.route("/api/sensors", methods=["GET"])
def get_sensors():
    """Return current sensor readings."""
    sensors = get_sensor_data()
    return jsonify(sensors)


@app.route("/api/logs", methods=["GET"])
def get_logs():
    """Return recent activity logs (last 20)."""
    logs = get_activity_logs(20)
    return jsonify(logs)


@app.route("/api/ai/run", methods=["POST"])
def run_ai():
    """
    Manually trigger the AI automation engine.
    Returns a list of actions taken.
    """
    actions = ai.run_automation()
    return jsonify({"actions": actions})


@app.route("/api/energy", methods=["GET"])
def energy():
    """Return energy usage statistics."""
    stats = get_energy_stats()
    return jsonify(stats)


@app.route("/api/ai/recommendations", methods=["GET"])
def recommendations():
    """Return AI energy-saving recommendations."""
    recs = ai.get_recommendations()
    return jsonify({"recommendations": recs})


# ---------------------------------------------------
# Entry Point
# ---------------------------------------------------
if __name__ == "__main__":
    print("=" * 50)
    print(" Home Automation AI - A.Y. Dadabhai Institute")
    print(" Running on: http://127.0.0.1:5000")
    print("=" * 50)
    app.run(debug=True, use_reloader=False)
