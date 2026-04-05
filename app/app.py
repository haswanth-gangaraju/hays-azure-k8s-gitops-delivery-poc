"""
Flask application with Kafka producer integration.
Demonstrates event-driven architecture for Azure Kubernetes GitOps POC.
"""
import os
import json
import time
from flask import Flask, jsonify, request

app = Flask(__name__)
START_TIME = time.time()

# Kafka configuration (injected via Azure Key Vault / K8s secret)
KAFKA_BOOTSTRAP = os.environ.get("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
KAFKA_TOPIC = os.environ.get("KAFKA_TOPIC", "api-events")


def get_producer():
    """Create Kafka producer — gracefully handles missing Kafka in local dev."""
    try:
        from confluent_kafka import Producer
        return Producer({"bootstrap.servers": KAFKA_BOOTSTRAP})
    except Exception:
        return None


@app.route("/health")
def health():
    return jsonify({"status": "healthy", "uptime_seconds": int(time.time() - START_TIME)})


@app.route("/ready")
def ready():
    return jsonify({"status": "ready"})


@app.route("/events", methods=["POST"])
def publish_event():
    """Publish an event to Kafka topic."""
    payload = request.get_json(silent=True) or {}
    event = {
        "timestamp": time.time(),
        "source": "api",
        "data": payload,
    }
    producer = get_producer()
    if producer:
        producer.produce(KAFKA_TOPIC, json.dumps(event).encode("utf-8"))
        producer.flush()
        return jsonify({"status": "published", "topic": KAFKA_TOPIC})
    return jsonify({"status": "queued_local", "event": event})


@app.route("/")
def index():
    return jsonify({
        "service": "Azure K8s GitOps POC",
        "kafka_topic": KAFKA_TOPIC,
        "endpoints": ["/health", "/ready", "/events"],
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
