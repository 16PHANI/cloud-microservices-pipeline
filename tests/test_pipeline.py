import pytest
from fastapi.testclient import TestClient
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))
from main import app

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "Cloud Microservices Pipeline" in response.json()["service"]

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_ingest_valid():
    response = client.post("/pipeline/ingest", json={
        "key": "patient_id", "value": "PT001", "source": "hospital_a"
    })
    assert response.status_code == 200
    assert response.json()["status"] == "ingested"
    assert response.json()["latency_ms"] < 300

def test_ingest_missing_key():
    response = client.post("/pipeline/ingest", json={"key": "", "value": "test"})
    assert response.status_code == 400

def test_query_all():
    response = client.get("/pipeline/query")
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert isinstance(response.json()["records"], list)

def test_query_by_source():
    client.post("/pipeline/ingest", json={
        "key": "record", "value": "data", "source": "test_source"
    })
    response = client.get("/pipeline/query?source=test_source")
    assert response.status_code == 200
    assert len(response.json()["records"]) >= 1

def test_flush():
    response = client.delete("/pipeline/flush")
    assert response.status_code == 200
    assert response.json()["records_cleared"] is True
