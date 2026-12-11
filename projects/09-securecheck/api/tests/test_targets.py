"""Target onboarding, the verification state machine and the scan block."""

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
    get_settings.cache_clear()
    with TestClient(app) as test_client:
        yield test_client
    get_settings.cache_clear()


def create_target(client: TestClient, domain: str = "example.com", method: str = "dns_txt"):
    return client.post("/targets", json={"domain": domain, "method": method})


def test_create_target_starts_pending_with_a_challenge(client: TestClient) -> None:
    response = create_target(client)

    assert response.status_code == 201
    body = response.json()
    assert body["domain"] == "example.com"
    assert body["state"] == "pending"
    assert body["scan_blocked"] is True
    assert body["verified_at"] is None
    assert body["challenge"]["method"] == "dns_txt"
    assert body["challenge"]["record_name"] == "_securecheck-challenge.example.com"
    assert body["challenge"]["record_type"] == "TXT"
    assert body["challenge"]["record_value"] == body["token"]


def test_domain_is_normalised_and_validated(client: TestClient) -> None:
    normalised = create_target(client, domain="  HTTPS://WWW.Example.COM/path?x=1  ")
    assert normalised.status_code == 201
    assert normalised.json()["domain"] == "example.com"

    assert create_target(client, domain="not a domain").status_code == 422
    assert create_target(client, domain="127.0.0.1").status_code == 422
    assert create_target(client, domain="router.local").status_code == 422


def test_file_challenge_points_at_the_well_known_path(client: TestClient) -> None:
    response = create_target(client, method="http_file")

    assert response.status_code == 201
    challenge = response.json()["challenge"]
    assert challenge["method"] == "http_file"
    assert challenge["record_name"] is None
    assert challenge["file_url"].startswith("https://example.com/.well-known/securecheck/")
    assert challenge["file_url"].endswith(".txt")
    assert challenge["file_content"] == response.json()["token"]


def test_scan_is_blocked_until_ownership_is_verified(client: TestClient) -> None:
    target = create_target(client).json()

    blocked = client.post(f"/targets/{target['id']}/scans")
    assert blocked.status_code == 403
    assert "not verified" in blocked.json()["detail"].lower()

    verified = client.post(f"/targets/{target['id']}/verify")
    assert verified.status_code == 200
    assert verified.json()["verified"] is True
    assert verified.json()["target"]["state"] == "verified"
    assert verified.json()["target"]["scan_blocked"] is False
    assert verified.json()["target"]["verification_attempts"] == 1

    allowed = client.post(f"/targets/{target['id']}/scans")
    assert allowed.status_code == 201
    assert allowed.json()["status"] == "completed"

    scans = client.get(f"/targets/{target['id']}/scans")
    assert scans.status_code == 200
    assert [scan["status"] for scan in scans.json()] == ["completed"]


def test_failed_verification_keeps_the_scan_blocked(client: TestClient) -> None:
    target = create_target(client, domain="fail.example").json()

    result = client.post(f"/targets/{target['id']}/verify")
    assert result.status_code == 200
    body = result.json()
    assert body["verified"] is False
    assert body["target"]["state"] == "failed"
    assert body["target"]["scan_blocked"] is True
    assert body["target"]["verification_error"]

    assert client.post(f"/targets/{target['id']}/scans").status_code == 403


def test_list_and_fetch_targets(client: TestClient) -> None:
    created = create_target(client).json()

    listing = client.get("/targets")
    assert listing.status_code == 200
    assert [target["id"] for target in listing.json()] == [created["id"]]

    fetched = client.get(f"/targets/{created['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["domain"] == "example.com"

    assert client.get("/targets/does-not-exist").status_code == 404
    assert client.post("/targets/does-not-exist/verify").status_code == 404
    assert client.post("/targets/does-not-exist/scans").status_code == 404
