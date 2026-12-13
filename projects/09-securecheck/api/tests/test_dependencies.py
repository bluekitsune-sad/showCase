"""Dependency uploads match a bundled advisory snapshot and report fixes."""

from __future__ import annotations

import json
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


def upload(client: TestClient, filename: str, content: str):
    return client.post(
        "/dependencies/scan",
        files={"file": (filename, content.encode(), "text/plain")},
    )


def test_package_json_reports_vulnerable_dependency(client: TestClient) -> None:
    manifest = json.dumps({"dependencies": {"lodash": "^4.17.20", "express": "4.17.3"}})

    response = upload(client, "package.json", manifest)

    assert response.status_code == 201
    report = response.json()
    assert report["ecosystem"] == "npm"
    assert report["package_count"] == 2
    assert report["skipped"] == []
    titles = {finding["package"] for finding in report["findings"]}
    assert titles == {"lodash"}
    lodash = report["findings"][0]
    assert lodash["severity"] == "high"
    assert lodash["fixed_version"] == "4.17.21"
    assert lodash["installed_version"] == "4.17.20"
    assert "4.17.21 or later" in lodash["remediation"]


def test_requirements_reports_each_vulnerable_pin(client: TestClient) -> None:
    content = "\n".join(
        [
            "# production dependencies",
            "requests==2.30.0",
            "PyYAML==5.4",
            "flask==3.0.0",
        ]
    )

    response = upload(client, "requirements.txt", content)

    assert response.status_code == 201
    report = response.json()
    assert report["ecosystem"] == "pypi"
    assert report["package_count"] == 3
    packages = {finding["package"] for finding in report["findings"]}
    assert packages == {"requests", "pyyaml"}
    severities = {finding["package"]: finding["severity"] for finding in report["findings"]}
    assert severities == {"requests": "medium", "pyyaml": "high"}


def test_clean_manifest_returns_no_findings(client: TestClient) -> None:
    response = upload(client, "package.json", json.dumps({"dependencies": {"lodash": "4.17.21"}}))

    assert response.status_code == 201
    report = response.json()
    assert report["findings"] == []
    assert report["package_count"] == 1


def test_unsupported_file_is_rejected(client: TestClient) -> None:
    response = upload(client, "pom.xml", "<project />")

    assert response.status_code == 400
    assert "package.json" in response.json()["detail"]


def test_invalid_json_is_rejected(client: TestClient) -> None:
    response = upload(client, "package.json", "{not json")

    assert response.status_code == 400
    assert "not valid JSON" in response.json()["detail"]


def test_reports_are_listed_and_fetchable(client: TestClient) -> None:
    created = upload(client, "package.json", json.dumps({"dependencies": {"minimist": "1.2.5"}}))
    assert created.status_code == 201
    report_id = created.json()["id"]

    listing = client.get("/dependencies")
    assert listing.status_code == 200
    assert any(item["id"] == report_id for item in listing.json())

    fetched = client.get(f"/dependencies/{report_id}")
    assert fetched.status_code == 200
    assert fetched.json()["findings"][0]["package"] == "minimist"
