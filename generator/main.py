import os
import random
import time
import logging
from datetime import datetime, timedelta
import requests
from dotenv import load_dotenv

load_dotenv()

BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:5000")
GENERATOR_INTERVAL = int(os.getenv("GENERATOR_INTERVAL", "5"))

logging.basicConfig(level=logging.INFO)

def generate_sensor_reading():
    return {
        "sensor_id": f"temp-sensor-{random.randint(1, 10)}",
        "value": round(random.uniform(15.0, 30.0), 2),
        "timestamp": (datetime.utcnow() - timedelta(minutes=random.randint(0, 60))).isoformat() + "Z",
        "location": {
            "lat": round(55.75 + random.uniform(-0.1, 0.1), 6),
            "lon": round(37.61 + random.uniform(-0.1, 0.1), 6)
        }
    }

def send_to_backend(data):
    url = f"{BACKEND_URL}/api/v1/generator/data"
    response = requests.post(url, json=data, timeout=5)
    response.raise_for_status()
    return response

def main():
    
    time.sleep(10)
    logging.info("Generator started")
    while True:
        try:
            data = generate_sensor_reading()
            send_to_backend(data)
            logging.info(f"Sent: {data['sensor_id']} = {data['value']}")
        except Exception as e:
            logging.error(f"Failed to send data: {str(e)}")
        time.sleep(GENERATOR_INTERVAL)

if __name__ == "__main__":
    main()