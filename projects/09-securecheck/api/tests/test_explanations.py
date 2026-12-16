"""Plain-English explanations are generated, persisted and shown per finding."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.config import get_settings
from app.db import connect
from app.main import app
from app.services.explanations import get_explainer, mock_explanation


@pytest.fixture
def client(tmp_path, monkeypatch) -> Iterator[TestClient]:
    monkeypatch.setenv("SECURECHECK_DATABASE_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("SECURECHECK_SEED_DEMO", "false")
    monkeypatch.setenv("SECURECHECK_SCAN_MODE", "mock")
    monkeypatch.setenv("SECURECHECK_AI_PROVIDER", "mock")
    get_settings.cache_clear()
    with TestClient(app) as test_client:
        yield test_client
    get_settings.cache_clear()


def run_scan(client: TestClient, domain: str = "northwind-studio.example") -> dict:
    created = client.post("/targets", json={"domain": domain, "method": "dns_txt"}).json()
    client.post(f"/targets/{created['id']}/verify")
    return client.post(f"/targets/{created['id']}/scans").json()


def test_every_finding_has_an_explanation(client: TestClient) -> None:
    scan = run_scan(client)

    assert scan["findings"]
    for finding in scan["findings"]:
        assert finding["explanation"]
        assert finding["title"] in finding["explanation"]


def test_explanations_are_persisted_with_the_mock_provider(client: TestClient) -> None:
    scan = run_scan(client)

    with connect() as connection:
        rows = connection.execute(
            "SELECT provider, body FROM finding_explanations WHERE finding_id = ?",
            (scan["findings"][0]["id"],),
        ).fetchall()

    assert rows
    assert rows[0]["provider"] == "mock"
    assert rows[0]["body"] == scan["findings"][0]["explanation"]


def test_mock_explanation_is_deterministic_and_specific() -> None:
    kwargs = {
        "title": "DMARC record is missing",
        "severity": "low",
        "category": "dns",
        "evidence": "No TXT record beginning v=DMARC1 was found at _dmarc.",
        "remediation": "Publish a DMARC TXT record starting with v=DMARC1.",
    }

    first = mock_explanation(**kwargs)
    second = mock_explanation(**kwargs)

    assert first == second
    assert "DMARC record is missing" in first
    assert "v=DMARC1" in first


def test_provider_without_a_key_falls_back_to_mock(client: TestClient, monkeypatch) -> None:
    monkeypatch.setenv("SECURECHECK_AI_PROVIDER", "openai")
    monkeypatch.setenv("SECURECHECK_AI_API_KEY", "")
    get_settings.cache_clear()
    try:
        assert get_explainer().name == "mock"
    finally:
        get_settings.cache_clear()
