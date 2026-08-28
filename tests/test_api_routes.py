import json
import pytest
from app import create_app
from app.config import Config


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


def test_health_endpoint(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "online"
    assert "default_model" in data
    assert "available_models" in data
    assert len(data["available_models"]) >= 1
    # Verify primary model exists
    assert any(m["id"] == "gemini-3.5-flash" for m in data["available_models"])


def test_models_endpoint(client):
    response = client.get("/api/models")
    assert response.status_code == 200
    data = response.get_json()
    assert "models" in data
    assert any(m["id"] == "gemini-3.5-flash" for m in data["models"])
    assert any("Flash" in m["name"] for m in data["models"])


def test_detect_intent_endpoint(client):
    response = client.post(
        "/api/detect-intent",
        json={"text": "How do I implement binary search in Python?"},
    )
    assert response.status_code == 200
    data = response.get_json()
    assert data["intent"] == "coding"
    assert data["confidence"] > 0.5
    assert "recommended_system_prompt" in data


def test_chat_endpoint_validation_error(client):
    # Empty message should return validation error 422
    response = client.post("/api/chat", json={"message": ""})
    assert response.status_code == 422


def test_chat_endpoint_missing_json(client):
    response = client.post("/api/chat", data="not json", content_type="text/plain")
    assert response.status_code == 400


def test_chat_stream_endpoint_missing_json(client):
    response = client.post("/api/chat/stream", data="not json", content_type="text/plain")
    assert response.status_code == 400


def test_chat_stream_endpoint_validation_error(client):
    response = client.post("/api/chat/stream", json={"message": ""})
    assert response.status_code == 422


def test_web_routes_index(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"AI Assistant" in response.data or b"AI Chat" in response.data
    assert b"model-selector-btn" in response.data
