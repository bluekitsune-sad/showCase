"""Plain-English explanations for findings.

The default provider is a deterministic mock, so the demo runs offline with no
key and no spend. A real OpenAI-compatible provider is opt-in via env and falls
back to the mock if it errors, so a report never loses its explanation.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Protocol

from app.config import get_settings
from app.db import connect

SEVERITY_LEAD = {
    "high": "This is one of the more urgent items",
    "medium": "This is worth fixing soon",
    "low": "This is a small hardening step",
}

CATEGORY_CONTEXT = {
    "dns": (
        "Email authentication rests on DNS, so a missing record makes it easier to send mail "
        "that looks like it came from this domain."
    ),
    "tls": (
        "Transport security protects data in transit, and browsers warn visitors when it is "
        "weak or misconfigured."
    ),
    "headers": (
        "These headers tell the browser how to behave; a missing one widens the damage a single "
        "mistake can do."
    ),
    "cookies": (
        "Cookie flags decide whether a stolen cookie can be reused over plain HTTP or read by "
        "scripts on the page."
    ),
    "configuration": (
        "Small configuration details make a site easier to fingerprint and give an attacker a "
        "head start."
    ),
}


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _sentence(value: str) -> str:
    text = value.strip()
    if text and not text.endswith("."):
        text += "."
    return text


def mock_explanation(
    *,
    title: str,
    severity: str,
    category: str,
    evidence: str,
    remediation: str,
) -> str:
    """Deterministic explanation that restates the actual finding and fix."""

    lead = SEVERITY_LEAD.get(severity, "This is worth a look")
    context = CATEGORY_CONTEXT.get(category, "This is a configuration detail worth reviewing.")
    return (
        f"{lead}: {title}. {_sentence(evidence)} {context} {_sentence(remediation)}"
    )


class Explainer(Protocol):
    name: str

    def explain(
        self,
        *,
        title: str,
        severity: str,
        category: str,
        evidence: str,
        remediation: str,
    ) -> str: ...


class MockExplainer:
    name = "mock"

    def explain(
        self,
        *,
        title: str,
        severity: str,
        category: str,
        evidence: str,
        remediation: str,
    ) -> str:
        return mock_explanation(
            title=title,
            severity=severity,
            category=category,
            evidence=evidence,
            remediation=remediation,
        )


class OpenAIExplainer:
    name = "openai"

    def __init__(self, api_key: str, base_url: str, model: str, timeout: int = 20) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def explain(
        self,
        *,
        title: str,
        severity: str,
        category: str,
        evidence: str,
        remediation: str,
    ) -> str:
        import httpx

        prompt = (
            "Explain this website security finding to a non-technical owner in two or three "
            "plain sentences. Say what it means for them and why it matters. Do not repeat the "
            "severity label or invent details.\n\n"
            f"Finding: {title}\nSeverity: {severity}\nCategory: {category}\n"
            f"Evidence: {evidence}\nRecommended fix: {remediation}"
        )
        response = httpx.post(
            f"{self.base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.2,
            },
            timeout=self.timeout,
        )
        response.raise_for_status()
        body = response.json()
        return str(body["choices"][0]["message"]["content"]).strip()


def get_explainer() -> Explainer:
    settings = get_settings()
    if settings.ai_provider == "mock" or not settings.ai_api_key:
        return MockExplainer()
    return OpenAIExplainer(
        api_key=settings.ai_api_key,
        base_url=settings.ai_base_url,
        model=settings.ai_model,
    )


def explain_scan(scan_id: str) -> None:
    """Generate and persist an explanation for any finding that lacks one."""

    explainer = get_explainer()
    with connect() as connection:
        finding_rows = connection.execute(
            """
            SELECT id, title, severity, category, evidence, remediation
              FROM findings
             WHERE scan_id = ?
             ORDER BY rowid
            """,
            (scan_id,),
        ).fetchall()
        existing = {
            row["finding_id"]
            for row in connection.execute(
                """
                SELECT finding_id FROM finding_explanations
                 WHERE finding_id IN (SELECT id FROM findings WHERE scan_id = ?)
                """,
                (scan_id,),
            )
        }
        now = _now()
        for row in finding_rows:
            if row["id"] in existing:
                continue
            provider = explainer.name
            try:
                body = explainer.explain(
                    title=row["title"],
                    severity=row["severity"],
                    category=row["category"],
                    evidence=row["evidence"],
                    remediation=row["remediation"],
                )
            except Exception:
                body = mock_explanation(
                    title=row["title"],
                    severity=row["severity"],
                    category=row["category"],
                    evidence=row["evidence"],
                    remediation=row["remediation"],
                )
                provider = "mock-fallback"
            connection.execute(
                """
                INSERT INTO finding_explanations (id, finding_id, provider, body, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (uuid.uuid4().hex, row["id"], provider, body, now),
            )


def get_explanations(scan_id: str) -> dict[str, str]:
    with connect() as connection:
        rows = connection.execute(
            """
            SELECT finding_explanations.finding_id AS finding_id, finding_explanations.body AS body
              FROM finding_explanations
              JOIN findings ON findings.id = finding_explanations.finding_id
             WHERE findings.scan_id = ?
             ORDER BY finding_explanations.rowid
            """,
            (scan_id,),
        ).fetchall()
    return {row["finding_id"]: row["body"] for row in rows}
