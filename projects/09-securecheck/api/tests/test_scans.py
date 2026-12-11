"""Passive checks run for a verified target and produce a readable report."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.config import get_settings
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch) -> Iterator[TestClient]:
    monkeypatch.setenv("SECURECHECK_DATABASE_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("SECURECHECK_SEED_DEMO", "false")
    monkeypatch.setenv("SECURECHECK_SCAN_MODE", "mock")
    get_settings.cache_clear()
    with TestClient(app) as test_client:
        yield test_client
    get_settings.cache_clear()


def verified_target(client: TestClient, domain: str = "maison-store.example") -> dict:
    created = client.post("/targets", json={"domain": domain, "method": "dns_txt"}).json()
    verified = client.post(f"/targets/{created['id']}/verify")
    assert verified.status_code == 200
    assert verified.json()["verified"] is True
    return verified.json()["target"]


def test_scan_runs_passive_checks_and_grades_headers(client: TestClient) -> None:
    target = verified_target(client)

    response = client.post(f"/targets/{target['id']}/scans")

    assert response.status_code == 201
    scan = response.json()
    assert scan["status"] == "completed"
    assert scan["grade"] == "B"
    assert scan["finished_at"] is not None
    categories = {check["category"] for check in scan["checks"]}
    assert categories == {"dns", "tls", "headers", "cookies", "configuration"}
    assert any(finding["title"].startswith("Permissions-Policy") for finding in scan["findings"])
    assert all(check["scan_id"] == scan["id"] for check in scan["checks"])


def test_scan_detail_is_fetchable_and_lists_findings(client: TestClient) -> None:
    target = verified_target(client, domain="northwind-studio.example")
    created = client.post(f"/targets/{target['id']}/scans").json()

    detail = client.get(f"/scans/{created['id']}")

    assert detail.status_code == 200
    body = detail.json()
    assert body["domain"] == "northwind-studio.example"
    assert body["status"] == "completed"
    assert body["grade"] == "D"
    severities = {finding["severity"] for finding in body["findings"]}
    assert "high" in severities
    assert any("cookie" in finding["title"].lower() for finding in body["findings"])


def test_scan_records_last_checked_on_the_target(client: TestClient) -> None:
    target = verified_target(client)

    client.post(f"/targets/{target['id']}/scans")

    refreshed = client.get(f"/targets/{target['id']}").json()
    assert refreshed["last_checked_at"] is not None


def test_missing_scan_returns_404(client: TestClient) -> None:
    assert client.get("/scans/does-not-exist").status_code == 404
