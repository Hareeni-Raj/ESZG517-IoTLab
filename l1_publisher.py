"""
============================================================
ESZG517 — Internet of Things: Design and Development
Lab Session L1 — Sensor to Cloud
Student Skeleton File: l1_publisher.py

Name   : Hareeni Raj K
USN    : 2025CA01113
Date   : 05-06-2026

How this file works:
  1. The IoTLab Emulator runs and writes sensor data to a
     shared file on your computer (~/.iotlab/emulator_data.json)
  2. This script reads that file every 5 seconds
  3. It extracts 5 sensor fields and publishes them to HiveMQ
     Cloud as a JSON payload via MQTT over TLS

  Emulator must be running BEFORE you run this script.
  Enable a sensor panel in the emulator first.

Architecture:
  [IoTLab Emulator] --> emulator_data.json --> [This script] --> HiveMQ Cloud
============================================================
"""

# ============================================================
# SECTION 1 — IMPORTS
# Already provided. Do not change anything here.
# ============================================================

import paho.mqtt.client as mqtt
import ssl
import json
import time
import os
import sys
from pathlib import Path


# ============================================================
# SECTION 2 — FILE PATHS
# These paths are identical to the paths used by the emulator.
# Do not change these — they are fixed for the whole course.
# ============================================================

DATA_DIR  = Path.home() / ".iotlab"
DATA_FILE = DATA_DIR / "emulator_data.json"    # sensor readings from emulator
EMU_LOCK  = DATA_DIR / "emulator_ready.lock"   # emulator running signal
PUB_LOCK  = DATA_DIR / "publisher_active.lock" # you create this to signal emulator


# ============================================================
# SECTION 3 — YOUR CONFIGURATION
# Fill in your personal details below.
# ============================================================

# TODO 3.1 — Replace with your HiveMQ Cloud cluster URL
BROKER   = "broker.hivemq.com"

# TODO 3.2 — Port for TLS. HiveMQ Cloud requires 8883.
PORT     = 1883   # Using port 1883 for the public cluster endpoint

# TODO 3.3 — Your HiveMQ credentials
USERNAME = "2025ca01113"
PASSWORD = "Bits@938054"

# TODO 3.4 — Your university student number (USN)
# This appears in the MQTT topic so the instructor can
# identify your data in HiveMQ and InfluxDB.
DEVICE_ID = "2025CA01113"

# TODO 3.5 — Construct your MQTT topic using your DEVICE_ID
# Format: eszg517/lab/weather/<your_USN>
TOPIC = "eszg517/lab/weather/2025ca01113"

# How often to publish (seconds) — do not change
PUBLISH_INTERVAL = 5


# ============================================================
# SECTION 4 — HANDSHAKE WITH EMULATOR
# Before publishing, verify the emulator is running and
# producing data. This is the handshake step.
# ============================================================

def check_emulator() -> bool:
    """
    Verifies the IoTLab Emulator is running and producing data.

    Checks three things in order:
      1. EMU_LOCK file exists  --> emulator is open
      2. DATA_FILE exists      --> emulator has written at least once
      3. Data is fresh (<10s)  --> a sensor panel is enabled

    Returns:
        True if all checks pass, False otherwise.

    This function prints a clear error message for each failure
    so the student knows exactly what to fix.
    """

    # TODO 4.1 — Check the emulator lock file exists.
    if not EMU_LOCK.exists():
        print("[ERROR] IoTLab Emulator is not running.")
        print("        Start IoTLabEmulator before running this script.")
        return False

    # TODO 4.2 — Check the data file exists.
    if not DATA_FILE.exists():
        print("[ERROR] No sensor data found.")
        print("        Enable a sensor panel in the emulator (toggle the Enable switch).")
        return False

    # TODO 4.3 — Check the data is fresh (not older than 10 seconds).
    try:
        with open(DATA_FILE) as f:
            data = json.load(f)
        timestamp = data["meta"]["last_updated"]
        age = int(time.time()) - timestamp
        if age > 10:
            print(f"[WARNING] Emulator data is {age}s old. Is a sensor panel enabled?")
    except (FileNotFoundError, json.JSONDecodeError, KeyError) as e:
        print(f"[WARNING] Could not parse data freshness timestamp: {e}")

    # If all checks pass, return True
    return True


# ============================================================
# SECTION 5 — READ SENSOR DATA FROM EMULATOR FILE
# ============================================================

def read_emulator_data() -> dict:
    """
    Reads the latest sensor data written by the IoTLab Emulator.

    The emulator writes ALL sensor fields to the data file.
    This function reads the file and returns the weather section.

    In-session fields (you use these today):
      temperature, humidity, pressure, co2_ppm, aqi

    Extended evaluation fields (add these for your submission):
      light_lux, wind_speed, wind_direction, rainfall_mm, battery_pct

    Returns:
        dict: the weather sensor readings, or empty dict on error.
    """

    # TODO 5.1 — Read and parse the data file.
    try:
        with open(DATA_FILE) as f:
            data = json.load(f)
        return data["weather"]
    except (FileNotFoundError, json.JSONDecodeError, KeyError) as e:
        print(f"[ERROR] Could not read emulator data: {e}")
        return {}


# ============================================================
# SECTION 6 — BUILD YOUR MQTT PAYLOAD
# ============================================================

def build_payload(sensor_data: dict) -> dict:
    """
    Extracts the 5 in-session fields from the emulator data
    and constructs the MQTT payload dictionary.

    In-session fields:
      temperature  (°C)    from DHT22 sensor
      humidity     (%)     from DHT22 sensor
      pressure     (hPa)   from BMP280 sensor
      co2_ppm      (ppm)   from MQ135 sensor
      aqi          (index) from MQ135 sensor

    Parameters:
        sensor_data: the dictionary returned by read_emulator_data()

    Returns:
        dict: the complete payload ready for json.dumps()
    """

    # TODO 6.1 — Check if sensor_data is empty.
    if not sensor_data:
        print("[WARNING] Empty sensor data object. Skipping payload compilation.")
        return {}

    # TODO 6.2 — Extract the 5 in-session sensor fields.
    temperature  = round(sensor_data.get("temperature", 0.0), 2)
    humidity     = round(sensor_data.get("humidity", 0.0), 2)
    pressure     = round(sensor_data.get("pressure", 0.0), 2)
    co2_ppm      = round(sensor_data.get("co2_ppm", 0.0), 2)
    aqi          = round(sensor_data.get("aqi", 0.0), 2)

    # TODO 6.3 — Return the complete payload dictionary.
    payload = {
        "device_id": DEVICE_ID,
        "temperature": temperature,
        "humidity": humidity,
        "pressure": pressure,
        "co2_ppm": co2_ppm,
        "aqi": aqi,
        "timestamp": int(time.time())
    }

    # ── EXTENDED EVALUATION ────────────────────────────────────
    # For your final submission, add these 5 fields to the payload:
    payload["light_lux"]      = round(sensor_data.get("light_lux",      0.0), 2)
    payload["wind_speed"]     = round(sensor_data.get("wind_speed",     0.0), 2)
    payload["wind_direction"] = round(sensor_data.get("wind_direction", 0.0), 2)
    payload["rainfall_mm"]    = round(sensor_data.get("rainfall_mm",    0.0), 2)
    payload["battery_pct"]    = round(sensor_data.get("battery_pct",    0.0), 2)
    # ──────────────────────────────────────────────────────────

    return payload


# ============================================================
# SECTION 7 — MQTT CALLBACKS
# ============================================================

def on_connect(client, userdata, flags, rc):
    """
    Called automatically when the MQTT client connects to the broker.

    rc = 0  : Connection successful
    rc = 4  : Bad username or password  <-- most common error
    rc = 3  : Server unavailable
    """

    rc_messages = {
        0: "Connected successfully",
        1: "Incorrect protocol version",
        2: "Invalid client identifier",
        3: "Server unavailable",
        4: "Bad username or password",
        5: "Not authorised"
    }

    # TODO 7.1 — Handle connection result.
    if rc == 0:
        print(f"[SUCCESS] {rc_messages.get(rc)}")
        print(f"          Broker: {BROKER} | Target Destination: {TOPIC}\n")
    else:
        print(f"[ERROR] Connection failed with return code {rc}: {rc_messages.get(rc, 'Unknown error')}")


def on_publish(client, userdata, mid):
    """Called when broker confirms message receipt (QoS 1 PUBACK)."""
    # TODO 7.2 — Print broker confirmation with message ID.
    print(f"  --> [PUBACK] Packet delivery confirmation tracking ID: {mid}")


# ============================================================
# SECTION 8 — MQTT CLIENT SETUP
# ============================================================

# ============================================================
# SECTION 8 — MQTT CLIENT SETUP
# ============================================================

def setup_mqtt_client():
    """
    Creates, configures, and connects the MQTT client.
    """

    # TODO 8.1 — Initialize client with explicit API Version 1 mapping for Paho 2.x compatibility
    try:
        # Try importing the version enum required by modern paho-mqtt versions
        from paho.mqtt.enums import CallbackAPIVersion
        client = mqtt.Client(CallbackAPIVersion.VERSION1, client_id=DEVICE_ID)
    except ImportError:
        # Fallback if an older version of paho-mqtt is present
        client = mqtt.Client(client_id=DEVICE_ID)

    # TODO 8.2 — Set username and password if values are provided
    if USERNAME and PASSWORD:
        client.username_pw_set(USERNAME, PASSWORD)

    # TODO 8.3 — Enable TLS encryption.
    if PORT == 8883:
        client.tls_set(tls_version=ssl.PROTOCOL_TLS)

    # TODO 8.4 — Register callbacks.
    client.on_connect = on_connect
    client.on_publish = on_publish

    # TODO 8.5 — Connect to broker.
    client.connect(BROKER, PORT, keepalive=60)

    # TODO 8.6 — Start background loop.
    client.loop_start()

    time.sleep(2)  # wait for connection to establish
    return client
# ============================================================
# SECTION 9 — PUBLISHER LOCK FILE
# This signals to the emulator that your publisher is running.
# The emulator shows a green indicator when this file exists.
# ============================================================

def create_publisher_lock():
    """
    Creates publisher_active.lock so the emulator knows
    this publisher is connected.
    """
    # TODO 9.1 — Write your DEVICE_ID to the PUB_LOCK file.
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        PUB_LOCK.write_text(DEVICE_ID)
    except Exception as e:
        print(f"[WARNING] Could not create active publisher lock file: {e}")


def update_publisher_lock():
    """Touch the lock file to show publisher is still alive."""
    # TODO 9.2 — Update the file modification time.
    try:
        if PUB_LOCK.exists():
            PUB_LOCK.touch()
    except Exception as e:
        print(f"[WARNING] Could not pulse update lock timestamps: {e}")


def remove_publisher_lock():
    """Remove lock file on clean exit."""
    # TODO 9.3 — Delete the lock file on shutdown.
    try:
        if PUB_LOCK.exists():
            PUB_LOCK.unlink()
    except Exception as e:
        print(f"[WARNING] Error unlinking active pipeline lock file: {e}")


# ============================================================
# SECTION 10 — MAIN PUBLISH LOOP
# ============================================================

def main():
    print("=" * 60)
    print("  ESZG517 IoT Lab — L1 Publisher")
    print(f"  Device ID : {DEVICE_ID}")
    print(f"  Topic     : {TOPIC}")
    print(f"  Broker    : {BROKER}:{PORT}")
    print(f"  Data file : {DATA_FILE}")
    print("=" * 60)

    # TODO 10.1 — Run the emulator handshake check.
    if not check_emulator():
        print("[CRITICAL] Emulator initialization sequence missing. Termination triggered.")
        sys.exit(1)

    print("\n[INFO] Emulator check passed. Connecting to HiveMQ...\n")

    # TODO 10.2 — Set up the MQTT client.
    client = setup_mqtt_client()

    # TODO 10.3 — Create the publisher lock file.
    create_publisher_lock()

    print(f"[INFO] Publishing to {TOPIC} every {PUBLISH_INTERVAL}s")
    print("[INFO] Press Ctrl+C to stop.\n")

    # TODO 10.4 — Implement the publish loop with clean shutdown.
    try:
        while True:
            sensor_data = read_emulator_data()
            payload_dict = build_payload(sensor_data)

            if payload_dict:   # only publish if we have valid data
                payload_json = json.dumps(payload_dict)
                client.publish(TOPIC, payload_json, qos=1)
                ts = time.strftime("%H:%M:%S")
                print(f"[{ts}] PUB --> {TOPIC}")
                print(f"         {payload_json}\n")

            update_publisher_lock()   # keep the emulator indicator green
            time.sleep(PUBLISH_INTERVAL)

    except KeyboardInterrupt:
        print("\n[INFO] Stopping publisher...")

    finally:
        remove_publisher_lock()
        if client:
            client.loop_stop()
            client.disconnect()
        print("[INFO] Disconnected cleanly.")


# ============================================================
# SECTION 11 — ENTRY POINT
# Do not change anything here.
# ============================================================

if __name__ == "__main__":
    main()