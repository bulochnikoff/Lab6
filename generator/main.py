import os
import random
import time
import logging
import threading
from datetime import datetime, timedelta
import requests
from flask import Flask, jsonify
from dotenv import load_dotenv
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

load_dotenv()

BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:5000")
GENERATOR_INTERVAL = int(os.getenv("GENERATOR_INTERVAL", "5"))
SERVICE_ID = os.getenv("HOSTNAME", "generator-default")
CONSUL_URL = os.getenv("CONSUL_URL", "http://consul:8500")

logging.basicConfig(level=logging.INFO)

app = Flask(__name__)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({"status": "ok"}), 200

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

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10),
       retry=retry_if_exception_type(requests.RequestException))
def send_to_backend(data):
    url = f"{BACKEND_URL}/api/v1/generator/data"
    response = requests.post(url, json=data, timeout=5)
    response.raise_for_status()
    return response

def register_in_consul():
    try:
        payload = {
            "id": f"generator-{SERVICE_ID}",
            "address": "generator:8000",
            "tags": ["data-generator", "iot"]
        }
        resp = requests.post(f"{BACKEND_URL}/discovery/register", json=payload, timeout=5)
        if resp.status_code == 200:
            logging.info("Successfully registered in Consul")
        else:
            logging.error(f"Failed to register: {resp.text}")
    except Exception as e:
        logging.error(f"Registration error: {e}")

def run_health_server():
    app.run(host='0.0.0.0', port=8000)

def main():
    # Запускаем health сервер в отдельном потоке
    threading.Thread(target=run_health_server, daemon=True).start()
    time.sleep(5)
    register_in_consul()
    logging.info("Generator started")
    while True:
        try:
            data = generate_sensor_reading()
            send_to_backend(data)
            logging.info(f"Sent: {data['sensor_id']} = {data['value']}")
        except Exception as e:
            logging.error(f"Failed to send data after retries: {str(e)}")
        time.sleep(GENERATOR_INTERVAL)

if __name__ == "__main__":
    main()