"""Passive checks for a verified target: DNS, TLS, headers, cookies, config.

Mock mode (the default) is deterministic and offline, so the demo runs from a
clean clone with no key and no network. Real mode performs read-only lookups
against the target's public endpoints: it never exploits, fuzzes or guesses.
"""

from __future__ import annotations

import hashlib
import socket
import ssl
import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime

from app.config import get_settings
from app.db import connect
from app.schemas import (
    Check,
    Finding,
    RemediationStep,
    ScanDetail,
    ScanDiff,
    ScanHistoryEntry,
)
from app.services import explanations
from app.services.verification import ensure_public

HEADERS: tuple[tuple[str, str, str, str], ...] = (
    (
        "content-security-policy",
        "Content-Security-Policy",
        "high",
        "Add a Content-Security-Policy that restricts scripts, styles and frames to trusted sources.",
    ),
    (
        "strict-transport-security",
        "Strict-Transport-Security",
        "high",
        "Send Strict-Transport-Security with a max-age of at least six months and includeSubDomains.",
    ),
    (
        "x-content-type-options",
        "X-Content-Type-Options",
        "medium",
        "Send X-Content-Type-Options: nosniff so browsers do not guess content types.",
    ),
    (
        "x-frame-options",
        "X-Frame-Options",
        "medium",
        "Send X-Frame-Options: DENY or SAMEORIGIN, or use a CSP frame-ancestors directive.",
    ),
    (
        "referrer-policy",
        "Referrer-Policy",
        "low",
        "Send Referrer-Policy: strict-origin-when-cross-origin to limit leaked URLs.",
    ),
    (
        "permissions-policy",
        "Permissions-Policy",
        "low",
        "Send a Permissions-Policy that disables browser features the site does not use.",
    ),
)



@dataclass
class FindingDraft:
    title: str
    severity: str
    evidence: str
    remediation: str


@dataclass
class CheckDraft:
    category: str
    name: str
    status: str
    summary: str
    detail: str
    findings: list[FindingDraft] = field(default_factory=list)


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _seed(domain: str) -> int:
    return int(hashlib.sha256(domain.encode()).hexdigest(), 16)


def _mock_state(domain: str) -> dict[str, object]:
    known: dict[str, dict[str, object]] = {
        "maison-store.example": {
            "spf": True,
            "dmarc": True,
            "cert_ok": True,
            "tls_protocols": True,
            "headers": {
                "content-security-policy": True,
                "strict-transport-security": True,
                "x-content-type-options": True,
                "x-frame-options": True,
                "referrer-policy": True,
                "permissions-policy": False,
            },
            "cookie_secure": True,
            "cookie_httponly": True,
            "cookie_samesite": True,
            "https_redirect": True,
            "banner_version": False,
            "server": "nginx",
            "robots": True,
        },
        "northwind-studio.example": {
            "spf": True,
            "dmarc": False,
            "cert_ok": True,
            "tls_protocols": False,
            "headers": {
                "content-security-policy": False,
                "strict-transport-security": True,
                "x-content-type-options": True,
                "x-frame-options": False,
                "referrer-policy": True,
                "permissions-policy": False,
            },
            "cookie_secure": True,
            "cookie_httponly": False,
            "cookie_samesite": False,
            "https_redirect": True,
            "banner_version": True,
            "server": "Apache/2.4.49",
            "robots": True,
        },
        "harbour-clinic.example": {
            "spf": True,
            "dmarc": False,
            "cert_ok": True,
            "tls_protocols": True,
            "headers": {
                "content-security-policy": True,
                "strict-transport-security": True,
                "x-content-type-options": True,
                "x-frame-options": True,
                "referrer-policy": False,
                "permissions-policy": False,
            },
            "cookie_secure": True,
            "cookie_httponly": True,
            "cookie_samesite": True,
            "https_redirect": True,
            "banner_version": False,
            "server": "cloudflare",
            "robots": True,
        },
    }

    if domain in known:
        state = {**known[domain]}
    else:
        seed = _seed(domain)
        state = {
            "spf": bool(seed & 1),
            "dmarc": bool((seed >> 1) & 1),
            "cert_ok": True,
            "tls_protocols": not bool((seed >> 2) & 1),
            "headers": {
                header[0]: bool((seed >> (index + 3)) & 1) for index, header in enumerate(HEADERS)
            },
            "cookie_secure": bool((seed >> 10) & 1),
            "cookie_httponly": bool((seed >> 11) & 1),
            "cookie_samesite": bool((seed >> 12) & 1),
            "https_redirect": bool((seed >> 13) & 1),
            "banner_version": bool((seed >> 14) & 1),
            "server": "nginx/1.25.3" if (seed >> 14) & 1 else "nginx",
            "robots": bool((seed >> 15) & 1),
        }
    state.setdefault("address", True)
    state.setdefault("address_detail", "A and AAAA records resolve to a public address.")
    state.setdefault("tls_reachable", True)
    state.setdefault("cert_detail", "The certificate chain is valid and matches the domain.")
    state.setdefault("tls_detail", "Only TLS 1.2 and TLS 1.3 are offered on port 443.")
    state.setdefault("cookies_present", True)
    state.setdefault("cookie_detail", "A session cookie was set with the expected flags.")
    return state


def _real_state(domain: str, timeout: int) -> dict[str, object]:
    import dns.resolver
    import httpx

    ensure_public(domain)

    state: dict[str, object] = {
        "headers": {},
        "address": False,
        "spf": False,
        "dmarc": False,
        "cert_ok": False,
        "tls_protocols": False,
        "cookie_secure": False,
        "cookie_httponly": False,
        "cookie_samesite": False,
        "https_redirect": False,
        "banner_version": False,
        "server": None,
        "robots": False,
    }

    resolver = dns.resolver.Resolver()
    resolver.lifetime = timeout
    try:
        answers = resolver.resolve(domain, "A")
        state["address"] = True
        state["address_detail"] = f"{len(answers)} A record(s) resolve publicly."
    except Exception:
        state["address_detail"] = "No public A record could be read."

    try:
        txt = " ".join(
            b"".join(answer.strings).decode("utf-8", "replace")
            for answer in resolver.resolve(domain, "TXT")
        )
        state["spf"] = "v=spf1" in txt
    except Exception:
        pass

    try:
        dmarc = " ".join(
            b"".join(answer.strings).decode("utf-8", "replace")
            for answer in resolver.resolve(f"_dmarc.{domain}", "TXT")
        )
        state["dmarc"] = "v=DMARC1" in dmarc
    except Exception:
        pass

    accepted: list[str] = []
    attempts = (
        ("TLS 1.0", ssl.TLSVersion.TLSv1),
        ("TLS 1.1", ssl.TLSVersion.TLSv1_1),
        ("TLS 1.2", ssl.TLSVersion.TLSv1_2),
        ("TLS 1.3", ssl.TLSVersion.TLSv1_3),
    )
    for label, version in attempts:
        try:
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            context.minimum_version = version
            context.maximum_version = version
            with socket.create_connection((domain, 443), timeout=timeout) as raw:
                with context.wrap_socket(raw, server_hostname=domain):
                    pass
            accepted.append(label)
        except (ssl.SSLError, OSError):
            continue

    state["tls_reachable"] = bool(accepted)
    if accepted:
        legacy = any(label in {"TLS 1.0", "TLS 1.1"} for label in accepted)
        modern = any(label in {"TLS 1.2", "TLS 1.3"} for label in accepted)
        state["tls_protocols"] = modern and not legacy
        state["tls_detail"] = f"Accepted {', '.join(accepted)} on port 443."
    else:
        state["tls_protocols"] = False
        state["tls_detail"] = "No TLS handshake completed on port 443."

    if accepted:
        try:
            context = ssl.create_default_context()
            with socket.create_connection((domain, 443), timeout=timeout) as raw:
                with context.wrap_socket(raw, server_hostname=domain) as tls:
                    cert = tls.getpeercert()
                    not_after = cert.get("notAfter") if cert else None
                    if not_after:
                        expires = datetime.fromtimestamp(
                            ssl.cert_time_to_seconds(not_after), UTC
                        )
                        state["cert_ok"] = expires > datetime.now(UTC)
                        state["cert_detail"] = (
                            f"The certificate is valid until {expires.date().isoformat()}."
                        )
                    else:
                        state["cert_detail"] = "The certificate did not include an expiry date."
        except ssl.SSLCertVerificationError as exc:
            state["cert_ok"] = False
            state["cert_detail"] = f"The certificate chain did not validate ({exc.reason})."
        except Exception as exc:
            state["cert_ok"] = False
            state["cert_detail"] = f"The certificate could not be read ({type(exc).__name__})."

    headers: dict[str, bool] = state["headers"]  # type: ignore[assignment]
    try:
        with httpx.Client(
            timeout=timeout,
            follow_redirects=True,
            headers={"User-Agent": "SecureCheck/0.1 (passive; authorised)"},
        ) as client:
            response = client.get(f"https://{domain}/")
            lowered = {key.lower(): value for key, value in response.headers.items()}
            for key, _label, _severity, _remediation in HEADERS:
                headers[key] = key in lowered
            server = lowered.get("server")
            state["server"] = server
            state["banner_version"] = bool(server and any(char.isdigit() for char in server))
            cookies = response.headers.get_list("set-cookie")
            state["cookies_present"] = bool(cookies)
            if cookies:
                state["cookie_secure"] = all("secure" in c.lower() for c in cookies)
                state["cookie_httponly"] = all("httponly" in c.lower() for c in cookies)
                state["cookie_samesite"] = all("samesite" in c.lower() for c in cookies)
                state["cookie_detail"] = f"{len(cookies)} Set-Cookie header(s) inspected."
            else:
                state["cookie_detail"] = "No cookies were set."
            try:
                http = client.get(f"http://{domain}/")
                state["https_redirect"] = str(http.url).startswith("https://")
            except httpx.HTTPError:
                pass
            try:
                state["robots"] = client.get(f"https://{domain}/robots.txt").status_code == 200
            except httpx.HTTPError:
                pass
    except httpx.HTTPError as exc:
        state["server_detail"] = f"The home page could not be fetched ({type(exc).__name__})."

    return state


def _check(
    category: str,
    name: str,
    status: str,
    summary: str,
    detail: str,
    findings: list[FindingDraft] | None = None,
) -> CheckDraft:
    return CheckDraft(category, name, status, summary, detail, findings or [])


def _checks_from_state(state: dict[str, object]) -> list[CheckDraft]:
    checks: list[CheckDraft] = []

    address = bool(state.get("address"))
    checks.append(
        _check(
            "dns",
            "Address records",
            "pass" if address else "warn",
            "The domain resolves publicly." if address else "No public address was found.",
            str(state.get("address_detail", "")),
        )
    )

    spf = bool(state.get("spf"))
    checks.append(
        _check(
            "dns",
            "SPF policy",
            "pass" if spf else "warn",
            "An SPF policy is published." if spf else "No SPF policy was found.",
            "SPF tells receiving mail servers which hosts may send email for this domain.",
            []
            if spf
            else [
                FindingDraft(
                    "SPF record is missing",
                    "medium",
                    "No TXT record beginning v=spf1 was found at the domain apex.",
                    "Publish an SPF TXT record listing your sending hosts and end it with -all.",
                )
            ],
        )
    )

    dmarc = bool(state.get("dmarc"))
    checks.append(
        _check(
            "dns",
            "DMARC policy",
            "pass" if dmarc else "warn",
            "A DMARC policy is published." if dmarc else "No DMARC policy was found.",
            "DMARC tells receivers what to do when a message fails SPF or DKIM checks.",
            []
            if dmarc
            else [
                FindingDraft(
                    "DMARC record is missing",
                    "low",
                    "No TXT record beginning v=DMARC1 was found at _dmarc.",
                    "Publish a DMARC TXT record starting with v=DMARC1 and a reporting address.",
                )
            ],
        )
    )

    if not bool(state.get("tls_reachable", True)):
        detail = str(state.get("tls_detail", "No TLS handshake completed on port 443."))
        checks.append(
            _check(
                "tls",
                "TLS reachability",
                "fail",
                "The endpoint could not be reached over TLS.",
                detail,
                [
                    FindingDraft(
                        "The site could not be reached over TLS",
                        "high",
                        detail,
                        "Check that the site serves HTTPS on port 443 and is reachable from the public internet.",
                    )
                ],
            )
        )
    else:
        cert_ok = bool(state.get("cert_ok"))
        checks.append(
            _check(
                "tls",
                "Certificate validity",
                "pass" if cert_ok else "fail",
                "The TLS certificate is valid for this domain."
                if cert_ok
                else "The TLS certificate is not valid.",
                str(state.get("cert_detail", "")),
                []
                if cert_ok
                else [
                    FindingDraft(
                        "TLS certificate is invalid or expired",
                        "high",
                        str(state.get("cert_detail", "")),
                        "Renew the certificate and serve the full chain, including intermediates.",
                    )
                ],
            )
        )

        protocols = bool(state.get("tls_protocols"))
        checks.append(
            _check(
                "tls",
                "Protocol configuration",
                "pass" if protocols else "warn",
                "Only modern TLS versions are offered."
                if protocols
                else "A legacy TLS version is still enabled.",
                str(state.get("tls_detail", "")),
                []
                if protocols
                else [
                    FindingDraft(
                        "Legacy TLS protocol enabled",
                        "medium",
                        "The server accepted a TLS version older than 1.2.",
                        "Disable TLS 1.0 and 1.1 and keep TLS 1.2 and 1.3 enabled.",
                    )
                ],
            )
        )

    headers: dict[str, bool] = state.get("headers", {})  # type: ignore[assignment]
    for key, label, severity, remediation in HEADERS:
        present = bool(headers.get(key))
        checks.append(
            _check(
                "headers",
                label,
                "pass" if present else "warn",
                f"{label} is present." if present else f"{label} is missing.",
                f"The response {'included' if present else 'did not include'} the {label} header.",
                []
                if present
                else [
                    FindingDraft(
                        f"{label} header is missing",
                        severity,
                        f"No {label} header was sent.",
                        remediation,
                    )
                ],
            )
        )

    if not bool(state.get("cookies_present", True)):
        checks.append(
            _check(
                "cookies",
                "Cookie flags",
                "pass",
                "No cookies were set by the home page.",
                str(state.get("cookie_detail", "No cookies were set.")),
            )
        )
    else:
        cookie_secure = bool(state.get("cookie_secure"))
        cookie_httponly = bool(state.get("cookie_httponly"))
        cookie_samesite = bool(state.get("cookie_samesite"))
        cookie_findings: list[FindingDraft] = []
        if not cookie_secure:
            cookie_findings.append(
                FindingDraft(
                    "Session cookie is not marked Secure",
                    "high",
                    "A cookie was set without the Secure attribute.",
                    "Add the Secure attribute so the cookie is only sent over HTTPS.",
                )
            )
        if not cookie_httponly:
            cookie_findings.append(
                FindingDraft(
                    "Session cookie is readable by scripts",
                    "medium",
                    "A cookie was set without the HttpOnly attribute.",
                    "Add HttpOnly to keep the cookie out of reach of JavaScript.",
                )
            )
        if not cookie_samesite:
            cookie_findings.append(
                FindingDraft(
                    "Session cookie has no SameSite policy",
                    "low",
                    "A cookie was set without a SameSite attribute.",
                    "Set SameSite=Lax, or Strict for cookies that never need cross-site use.",
                )
            )
        cookie_ok = bool(cookie_findings) is False
        checks.append(
            _check(
                "cookies",
                "Cookie flags",
                "pass" if cookie_ok else "warn",
                "Session cookies use Secure, HttpOnly and SameSite."
                if cookie_ok
                else "A session cookie is missing a guard flag.",
                str(state.get("cookie_detail", "")),
                cookie_findings,
            )
        )

    redirect = bool(state.get("https_redirect"))
    checks.append(
        _check(
            "configuration",
            "HTTPS redirect",
            "pass" if redirect else "warn",
            "Plain HTTP redirects to HTTPS." if redirect else "Plain HTTP did not redirect to HTTPS.",
            "The public site was requested over HTTP and observed for a redirect.",
            []
            if redirect
            else [
                FindingDraft(
                    "HTTP does not redirect to HTTPS",
                    "medium",
                    "The HTTP response was served without redirecting to HTTPS.",
                    "Redirect all HTTP requests to HTTPS at the edge or in the application.",
                )
            ],
        )
    )

    server = state.get("server")
    banner_version = bool(state.get("banner_version"))
    checks.append(
        _check(
            "configuration",
            "Server banner",
            "warn" if banner_version else "pass",
            "The server banner does not reveal a version."
            if not banner_version
            else "The server banner reveals software details.",
            f"Server header: {server}." if server else str(state.get("server_detail", "No Server header was sent.")),
            []
            if not banner_version
            else [
                FindingDraft(
                    "Server banner reveals software details",
                    "low",
                    f"The Server header reported: {server}.",
                    "Reduce the Server header to a product name without a version string.",
                )
            ],
        )
    )

    robots = bool(state.get("robots"))
    checks.append(
        _check(
            "configuration",
            "Robots policy",
            "pass" if robots else "warn",
            "A robots.txt file is published." if robots else "No robots.txt file was found.",
            "robots.txt is advisory, not access control, but a missing file can expose crawl noise.",
            []
            if robots
            else [
                FindingDraft(
                    "robots.txt is missing",
                    "low",
                    "No robots.txt file was returned at the site root.",
                    "Publish a robots.txt file that lists the paths crawlers should skip.",
                )
            ],
        )
    )

    return checks


def _grade(checks: list[CheckDraft]) -> str:
    missing = sum(
        1
        for check in checks
        if check.category == "headers" and check.status != "pass"
    )
    if missing == 0:
        return "A"
    if missing == 1:
        return "B"
    if missing == 2:
        return "C"
    if missing == 3:
        return "D"
    return "F"


SEVERITY_WEIGHTS = {"high": 25, "medium": 12, "low": 5}


def risk_score(checks: list[CheckDraft]) -> int:
    """Weighted 0–100 risk, where a higher number means more to fix."""

    penalty = sum(
        SEVERITY_WEIGHTS.get(finding.severity, 5)
        for check in checks
        for finding in check.findings
    )
    return min(100, penalty)


def risk_band(score: int | None) -> str | None:
    if score is None:
        return None
    if score >= 60:
        return "High"
    if score >= 35:
        return "Elevated"
    if score >= 15:
        return "Moderate"
    return "Low"


def run_scan(scan_id: str, domain: str) -> None:
    """Run checks for a scan row and store the result.

    Mock mode is deterministic; real mode fails soft, so an unreachable endpoint
    becomes a finding rather than an exception that hides the rest of the report.
    """

    settings = get_settings()
    try:
        if settings.scan_mode == "real":
            state = _real_state(domain, settings.scan_timeout_seconds)
        else:
            state = _mock_state(domain)
        checks = _checks_from_state(state)
        grade = _grade(checks)
        score = risk_score(checks)
    except Exception as exc:
        with connect() as connection:
            connection.execute(
                "UPDATE scans SET status = 'failed', error = ?, finished_at = ? WHERE id = ?",
                (f"{type(exc).__name__}: {exc}"[:500], _now(), scan_id),
            )
        return

    now = _now()
    with connect() as connection:
        for check in checks:
            check_id = uuid.uuid4().hex
            connection.execute(
                """
                INSERT INTO checks (id, scan_id, category, name, status, summary, detail, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (check_id, scan_id, check.category, check.name, check.status, check.summary, check.detail, now),
            )
            for finding in check.findings:
                connection.execute(
                    """
                    INSERT INTO findings (
                        id, scan_id, check_id, title, severity, category, evidence, remediation, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        uuid.uuid4().hex,
                        scan_id,
                        check_id,
                        finding.title,
                        finding.severity,
                        check.category,
                        finding.evidence,
                        finding.remediation,
                        now,
                    ),
                )
        connection.execute(
            "UPDATE scans SET status = 'completed', score = ?, grade = ?, finished_at = ? WHERE id = ?",
            (score, grade, now, scan_id),
        )
        connection.execute(
            """
            UPDATE targets
               SET last_checked_at = ?, updated_at = ?
             WHERE id = (SELECT target_id FROM scans WHERE id = ?)
            """,
            (now, now, scan_id),
        )

    explanations.explain_scan(scan_id)


def _check_row(row) -> Check:
    return Check(
        id=row["id"],
        scan_id=row["scan_id"],
        category=row["category"],
        name=row["name"],
        status=row["status"],
        summary=row["summary"],
        detail=row["detail"],
        created_at=row["created_at"],
    )


def _finding_row(row, explanation: str | None = None) -> Finding:
    return Finding(
        id=row["id"],
        scan_id=row["scan_id"],
        check_id=row["check_id"],
        title=row["title"],
        severity=row["severity"],
        category=row["category"],
        evidence=row["evidence"],
        remediation=row["remediation"],
        created_at=row["created_at"],
        explanation=explanation,
    )


SEVERITY_RANK = {"high": 0, "medium": 1, "low": 2}


def build_remediation_plan(findings: list[Finding]) -> list[RemediationStep]:
    ordered = sorted(
        findings,
        key=lambda finding: SEVERITY_RANK.get(finding.severity, len(SEVERITY_RANK)),
    )
    return [
        RemediationStep(
            priority=index,
            title=finding.title,
            severity=finding.severity,
            category=finding.category,
            remediation=finding.remediation,
        )
        for index, finding in enumerate(ordered, start=1)
    ]


def get_scan_detail(scan_id: str) -> ScanDetail | None:
    with connect() as connection:
        row = connection.execute(
            """
            SELECT scans.*, targets.domain AS domain
              FROM scans
              JOIN targets ON targets.id = scans.target_id
             WHERE scans.id = ?
            """,
            (scan_id,),
        ).fetchone()
        if row is None:
            return None
        check_rows = connection.execute(
            "SELECT * FROM checks WHERE scan_id = ? ORDER BY rowid",
            (scan_id,),
        ).fetchall()
        finding_rows = connection.execute(
            """
            SELECT * FROM findings
             WHERE scan_id = ?
             ORDER BY CASE severity WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END, rowid
            """,
            (scan_id,),
        ).fetchall()
    explanation_by_finding = explanations.get_explanations(scan_id)
    findings = [
        _finding_row(finding_row, explanation_by_finding.get(finding_row["id"]))
        for finding_row in finding_rows
    ]
    return ScanDetail(
        id=row["id"],
        target_id=row["target_id"],
        domain=row["domain"],
        status=row["status"],
        score=row["score"],
        grade=row["grade"],
        risk_band=risk_band(row["score"]),
        started_at=row["started_at"],
        finished_at=row["finished_at"],
        error=row["error"],
        checks=[_check_row(check_row) for check_row in check_rows],
        findings=findings,
        remediation_plan=build_remediation_plan(findings),
    )


def _findings_for_scan(connection, scan_id: str) -> list[Finding]:
    rows = connection.execute(
        """
        SELECT * FROM findings
         WHERE scan_id = ?
         ORDER BY CASE severity WHEN 'high' THEN 0 WHEN 'medium' THEN 1 ELSE 2 END, rowid
        """,
        (scan_id,),
    ).fetchall()
    return [_finding_row(row) for row in rows]


def _finding_identities(connection, scan_id: str) -> set[tuple[str, str]]:
    rows = connection.execute(
        "SELECT category, title FROM findings WHERE scan_id = ?",
        (scan_id,),
    ).fetchall()
    return {(row["category"], row["title"]) for row in rows}


def _previous_completed_scan(connection, row):
    """The last completed scan on the same target, before this one started."""

    if row["status"] != "completed":
        return None
    return connection.execute(
        """
        SELECT * FROM scans
         WHERE target_id = ?
           AND status = 'completed'
           AND started_at < ?
         ORDER BY started_at DESC
         LIMIT 1
        """,
        (row["target_id"], row["started_at"]),
    ).fetchone()


def _score_change(current, previous) -> int | None:
    if previous is None or current["score"] is None or previous["score"] is None:
        return None
    return current["score"] - previous["score"]


def _diff_counts(connection, current_row, previous_row) -> tuple[int, int, int | None]:
    current = _finding_identities(connection, current_row["id"])
    if previous_row is None:
        return len(current), 0, None
    previous = _finding_identities(connection, previous_row["id"])
    return len(current - previous), len(previous - current), _score_change(current_row, previous_row)


def get_scan_diff(scan_id: str) -> ScanDiff | None:
    """New and resolved findings, plus the score change, against the prior run."""

    with connect() as connection:
        row = connection.execute("SELECT * FROM scans WHERE id = ?", (scan_id,)).fetchone()
        if row is None:
            return None
        previous = _previous_completed_scan(connection, row)
        current_findings = _findings_for_scan(connection, scan_id)
        previous_findings = _findings_for_scan(connection, previous["id"]) if previous else []

    current_ids = {(finding.category, finding.title) for finding in current_findings}
    previous_ids = {(finding.category, finding.title) for finding in previous_findings}

    current_explanations = explanations.get_explanations(scan_id)
    previous_explanations = (
        explanations.get_explanations(previous["id"]) if previous else {}
    )

    new_findings = [
        finding.model_copy(
            update={"explanation": current_explanations.get(finding.id)}
        )
        for finding in current_findings
        if (finding.category, finding.title) not in previous_ids
    ]
    resolved_findings = [
        finding.model_copy(
            update={"explanation": previous_explanations.get(finding.id)}
        )
        for finding in previous_findings
        if (finding.category, finding.title) not in current_ids
    ]

    return ScanDiff(
        scan_id=row["id"],
        previous_scan_id=previous["id"] if previous else None,
        current_score=row["score"],
        previous_score=previous["score"] if previous else None,
        score_change=_score_change(row, previous),
        new_findings=new_findings,
        resolved_findings=resolved_findings,
        persisting_count=len(current_findings) - len(new_findings),
    )


def list_scan_history(target_id: str) -> list[ScanHistoryEntry]:
    """Every scan for a target, newest first, with its diff against the prior run."""

    with connect() as connection:
        rows = connection.execute(
            "SELECT * FROM scans WHERE target_id = ? ORDER BY started_at ASC",
            (target_id,),
        ).fetchall()
        entries: list[ScanHistoryEntry] = []
        last_completed = None
        for row in rows:
            if row["status"] == "completed":
                new_count, resolved_count, change = _diff_counts(connection, row, last_completed)
                previous_id = last_completed["id"] if last_completed else None
                last_completed = row
            else:
                new_count, resolved_count, change = 0, 0, None
                previous_id = last_completed["id"] if last_completed else None
            entries.append(
                ScanHistoryEntry(
                    id=row["id"],
                    status=row["status"],
                    score=row["score"],
                    grade=row["grade"],
                    risk_band=risk_band(row["score"]),
                    started_at=row["started_at"],
                    finished_at=row["finished_at"],
                    previous_scan_id=previous_id,
                    new_findings_count=new_count,
                    resolved_findings_count=resolved_count,
                    score_change=change,
                )
            )
    return list(reversed(entries))
