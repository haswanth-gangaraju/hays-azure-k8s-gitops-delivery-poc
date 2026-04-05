"""Tests for Azure Kubernetes GitOps POC."""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))

import pytest
from app import app as flask_app
from consumer import process_event


@pytest.fixture
def client():
    flask_app.config["TESTING"] = True
    with flask_app.test_client() as c:
        yield c


def test_health_check(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "healthy"


def test_ready_check(client):
    resp = client.get("/ready")
    assert resp.status_code == 200
    assert resp.get_json()["status"] == "ready"


def test_index(client):
    resp = client.get("/")
    assert resp.status_code == 200
    data = resp.get_json()
    assert "kafka_topic" in data


def test_publish_event_no_kafka(client):
    resp = client.post("/events", json={"action": "test", "user": "demo"})
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["status"] in ["published", "queued_local"]


def test_process_event_success():
    event = {"timestamp": 1000.0, "source": "api", "data": {"action": "click"}}
    result = process_event(event)
    assert result is True


def test_process_event_empty_data():
    event = {"timestamp": 1000.0, "source": "api", "data": {}}
    # Empty dict is falsy — should fail
    result = process_event(event)
    assert result is False


def test_process_event_missing_data():
    event = {"timestamp": 1000.0, "source": "api"}
    result = process_event(event)
    assert result is False
