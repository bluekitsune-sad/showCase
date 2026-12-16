"""Passive checks run for a verified target and produce a readable report."""

from __future__ import annotations

import socket
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.config import get_settings
from app.main import app
from app.schemas import Finding
from app.services.passive import _checks_from_state, build_remediation_plan, risk_band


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
    assert scan["score"] == 5
    assert scan["risk_band"] == "Low"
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
    assert body["score"] >= 60
    assert body["risk_band"] == "High"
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


def test_real_scan_refuses_domain_that_resolves_private(
    client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    target = verified_target(client)
    private_infos = [
        (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 0)),
        (socket.AF_INET6, socket.SOCK_STREAM, 6, "", ("::1", 0, 0, 0)),
    ]
    monkeypatch.setattr(socket, "getaddrinfo", lambda *args, **kwargs: private_infos)
    monkeypatch.setenv("SECURECHECK_SCAN_MODE", "real")
    get_settings.cache_clear()
    try:
        response = client.post(f"/targets/{target['id']}/scans")
    finally:
        monkeypatch.setenv("SECURECHECK_SCAN_MODE", "mock")
        get_settings.cache_clear()

    assert response.status_code == 201
    scan = response.json()
    assert scan["status"] == "failed"
    assert "non-public" in (scan["error"] or "")


def test_no_cookies_set_is_not_a_finding() -> None:
    checks = _checks_from_state(
        {"cookies_present": False, "cookie_detail": "No cookies were set."}
    )
    cookie_check = next(check for check in checks if check.category == "cookies")
    assert cookie_check.status == "pass"
    assert cookie_check.findings == []


def test_risk_band_thresholds() -> None:
    assert risk_band(None) is None
    assert risk_band(0) == "Low"
    assert risk_band(14) == "Low"
    assert risk_band(15) == "Moderate"
    assert risk_band(34) == "Moderate"
    assert risk_band(35) == "Elevated"
    assert risk_band(59) == "Elevated"
    assert risk_band(60) == "High"
    assert risk_band(100) == "High"


def test_unreachable_endpoint_is_reported_once() -> None:
    checks = _checks_from_state(
        {"tls_reachable": False, "tls_detail": "No TLS handshake completed on port 443."}
    )
    tls_checks = [check for check in checks if check.category == "tls"]
    assert len(tls_checks) == 1
    assert tls_checks[0].name == "TLS reachability"
    assert tls_checks[0].status == "fail"
    assert not any("Legacy" in check.name for check in tls_checks)


def test_scan_history_lists_runs_with_score_change(client: TestClient) -> None:
    target = verified_target(client)
    first = client.post(f"/targets/{target['id']}/scans").json()
    second = client.post(f"/targets/{target['id']}/scans").json()

    response = client.get(f"/targets/{target['id']}/scans/history")

    assert response.status_code == 200
    history = response.json()
    assert [entry["id"] for entry in history] == [second["id"], first["id"]]
    newest, oldest = history
    assert oldest["previous_scan_id"] is None
    assert oldest["new_findings_count"] == len(first["findings"])
    assert oldest["resolved_findings_count"] == 0
    assert oldest["score_change"] is None
    assert newest["previous_scan_id"] == first["id"]
    assert newest["new_findings_count"] == 0
    assert newest["resolved_findings_count"] == 0
    assert newest["score_change"] == 0


def test_scan_diff_reports_new_and_resolved_findings(client: TestClient) -> None:
    from app.db import connect

    target = verified_target(client)
    first = client.post(f"/targets/{target['id']}/scans").json()
    with connect() as connection:
        connection.execute(
            "UPDATE findings SET title = 'Old finding' WHERE scan_id = ?",
            (first["id"],),
        )
    second = client.post(f"/targets/{target['id']}/scans").json()

    response = client.get(f"/scans/{second['id']}/diff")

    assert response.status_code == 200
    diff = response.json()
    assert diff["previous_scan_id"] == first["id"]
    assert diff["score_change"] == 0
    assert {finding["id"] for finding in diff["new_findings"]} == {
        finding["id"] for finding in second["findings"]
    }
    assert {finding["title"] for finding in diff["resolved_findings"]} == {"Old finding"}
    assert diff["persisting_count"] == 0


def test_scan_diff_first_scan_has_no_previous(client: TestClient) -> None:
    target = verified_target(client)
    scan = client.post(f"/targets/{target['id']}/scans").json()

    diff = client.get(f"/scans/{scan['id']}/diff").json()

    assert diff["previous_scan_id"] is None
    assert diff["resolved_findings"] == []
    assert diff["new_findings"] == scan["findings"]
    assert diff["score_change"] is None


def test_missing_scan_diff_and_history_are_404(client: TestClient) -> None:
    assert client.get("/scans/does-not-exist/diff").status_code == 404
    assert client.get("/targets/does-not-exist/scans/history").status_code == 404


def test_scan_detail_includes_prioritised_remediation_plan(client: TestClient) -> None:
    target = verified_target(client, domain="northwind-studio.example")
    scan = client.post(f"/targets/{target['id']}/scans").json()

    plan = scan["remediation_plan"]

    assert [step["priority"] for step in plan] == list(range(1, len(plan) + 1))
    ranks = [{"high": 0, "medium": 1, "low": 2}[step["severity"]] for step in plan]
    assert ranks == sorted(ranks)
    findings_by_title = {finding["title"]: finding for finding in scan["findings"]}
    assert {step["title"] for step in plan} == set(findings_by_title)
    for step in plan:
        finding = findings_by_title[step["title"]]
        assert step["remediation"] == finding["remediation"]
        assert step["severity"] == finding["severity"]
        assert step["category"] == finding["category"]


def test_remediation_plan_is_empty_when_there_are_no_findings() -> None:
    assert build_remediation_plan([]) == []


def test_remediation_plan_orders_by_severity_and_uses_remediation() -> None:
    def finding(title: str, severity: str) -> Finding:
        return Finding(
            id=title,
            scan_id="scan",
            check_id=None,
            title=title,
            severity=severity,
            category="headers",
            evidence="evidence",
            remediation=f"Fix {title}.",
            created_at="2026-12-16T00:00:00Z",
        )

    plan = build_remediation_plan(
        [finding("Low item", "low"), finding("High item", "high"), finding("Medium item", "medium")]
    )

    assert [step.title for step in plan] == ["High item", "Medium item", "Low item"]
    assert [step.priority for step in plan] == [1, 2, 3]
    assert [step.remediation for step in plan] == [
        "Fix High item.",
        "Fix Medium item.",
        "Fix Low item.",
    ]
