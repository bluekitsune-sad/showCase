"""Smoke test for the API shell and its health endpoint."""

from fastapi.testclient import TestClient

from app.main import app


def test_health_reports_ok() -> None:
    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == "SecureCheck API"
    assert body["mock_mode"] is True
    assert "authorised" in body["acceptable_use"].lower()


def test_openapi_is_available() -> None:
    with TestClient(app) as client:
        response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "SecureCheck API" in response.json()["info"]["title"]
