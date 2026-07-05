import ssl
import paho.mqtt.client as mqtt
from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

# ---- Your credentials ----
HIVEMQ_HOST  = "6f3c83e8e91d45a49e5372698e025eff.s1.eu.hivemq.cloud"
HIVEMQ_USER  = "2025ca01113"
HIVEMQ_PASS  = "Bits@938054"
TOPIC        = "iot/lab/sensor"

INFLUX_URL   = "https://us-east-1-1.aws.cloud2.influxdata.com"
INFLUX_TOKEN = "nL7o00-hXaqOz5IgvfK24863-_QjK5BiuCabBQODNCQKcFNwW1k4OnTZ_ZWUSQ64W_H4Bd1UeCUAVhGgKiWi_Q=="
INFLUX_ORG   = "iot-lab-eszg517"
INFLUX_BUCKET= "iotlab"  # Ensure this matches your actual bucket name
# --------------------------

# Initialize InfluxDB Client
influx_client = InfluxDBClient(url=INFLUX_URL, token=INFLUX_TOKEN, org=INFLUX_ORG)
write_api = influx_client.write_api(write_options=SYNCHRONOUS)

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("Connected to HiveMQ Cloud Broker successfully!")
        client.subscribe(TOPIC)
    else:
        print(f"Connection failed with code {rc}")

def on_message(client, userdata, msg):
    payload = msg.payload.decode()
    print(f"[DATA] Received payload: {payload}")
    
    try:
        # Create a point structure for InfluxDB
        point = Point("environment_metrics")
        
        # Split the comma-separated key=value pairs
        pairs = payload.split(",")
        for pair in pairs:
            key, value = pair.split("=")
            point.field(key, float(value))
            
        # Write to InfluxDB
        write_api.write(bucket=INFLUX_BUCKET, org=INFLUX_ORG, record=point)
        print(f"[INFLUX] Written: successfully saved all fields to bucket '{INFLUX_BUCKET}'")
        
    except Exception as e:
        print(f"[ERROR] Failed to parse or write to InfluxDB: {e}")

# Initialize MQTT Client with Modern API version
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1, client_id="subscriber_check")
client.username_pw_set(HIVEMQ_USER, HIVEMQ_PASS)
client.tls_set(tls_version=ssl.PROTOCOL_TLS)

client.on_connect = on_connect
client.on_message = on_message

print("Starting Subscriber client...")
client.connect(HIVEMQ_HOST, 8883, keepalive=60)

# Keep running loop to listen for incoming messages
client.loop_forever()