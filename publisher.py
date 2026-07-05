import paho.mqtt.client as mqtt
import time
import random
import ssl

BROKER = "6f3c83e8e91d45a49e5372698e025eff.s1.eu.hivemq.cloud"
PORT = 8883
TOPIC = "iot/lab/sensor"

USER = "2025ca01113"
PASS = "Bits@938054"

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION1)
client.username_pw_set(USER, PASS)
client.tls_set(tls_version=ssl.PROTOCOL_TLS)
client.connect(BROKER, PORT)

print("Publisher started. Sending 10 sensor fields...")

while True:
    # Simulating 10 distinct sensor metrics
    temp = round(random.uniform(25, 35), 2)
    hum = round(random.uniform(40, 80), 2)
    press = round(random.uniform(980, 1020), 1)
    co2 = round(random.uniform(400, 1000), 0)
    tvoc = round(random.uniform(50, 300), 0)
    light = round(random.uniform(100, 800), 0)
    batt = round(random.uniform(80, 100), 1)
    vib = round(random.uniform(0.1, 2.5), 2)
    noise = round(random.uniform(35, 75), 1)
    status = random.choice([1, 1, 1, 0])

    # Constructing string with all 10 fields separated by commas
    msg = (f"temperature={temp},humidity={hum},pressure={press},"
           f"co2={co2},tvoc={tvoc},light={light},battery={batt},"
           f"vibration={vib},noise={noise},status={status}")

    print("[PUB]", msg)
    client.publish(TOPIC, msg)
    time.sleep(2)