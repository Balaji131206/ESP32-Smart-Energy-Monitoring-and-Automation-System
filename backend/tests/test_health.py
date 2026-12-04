"""Tests for the backend health endpoint and FastAPI app."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint_returns_ok() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "database" in data
    assert "version" in data


def test_swagger_docs_available() -> None:
    response = client.get("/docs")
    assert response.status_code == 200
