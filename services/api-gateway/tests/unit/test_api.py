"""Unit tests for api-gateway."""

from __future__ import annotations

from fastapi.testclient import TestClient

from api_gateway.main import app


def test_health() -> None:
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_list_filings_empty() -> None:
    client = TestClient(app)
    response = client.get("/v1/filings")
    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
