"""Dependency risk from an uploaded manifest and a bundled advisory snapshot.

The snapshot is deliberately small and offline: it covers a handful of common
npm and PyPI packages so the demo needs no network or advisory feed. A declared
package is matched by ecosystem, normalised name and version range, and every
match becomes a finding with a severity and the fixed version to move to.
"""

from __future__ import annotations

import json
import re
import uuid
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath

from packaging.version import InvalidVersion, Version

from app.db import connect
from app.schemas import DependencyFinding, DependencyReport


class UnsupportedDependencyFile(ValueError):
    """The uploaded manifest is not a package.json or requirements file."""


@dataclass(frozen=True)
class Advisory:
    ecosystem: str
    package: str
    advisory_id: str
    severity: str
    title: str
    detail: str
    introduced: str
    fixed_version: str


ADVISORIES: tuple[Advisory, ...] = (
    Advisory(
        "npm",
        "lodash",
        "CVE-2021-23337",
        "high",
        "Command injection in lodash template",
        "The template function accepted untrusted input and could execute commands through its "
        "compiled template source.",
        "0",
        "4.17.21",
    ),
    Advisory(
        "npm",
        "lodash",
        "CVE-2020-8203",
        "high",
        "Prototype pollution in lodash",
        "Defaults deep and related helpers merged attacker-controlled keys into object prototypes.",
        "0",
        "4.17.19",
    ),
    Advisory(
        "npm",
        "express",
        "CVE-2022-24999",
        "medium",
        "Query parser denial of service in express",
        "Crafted query strings could make the qs parser consume excessive time and memory.",
        "0",
        "4.17.3",
    ),
    Advisory(
        "npm",
        "minimist",
        "CVE-2021-44906",
        "high",
        "Prototype pollution in minimist",
        "Argument parsing could write to Object.prototype when given a crafted key.",
        "0",
        "1.2.6",
    ),
    Advisory(
        "npm",
        "axios",
        "CVE-2021-3749",
        "high",
        "Regular expression denial of service in axios",
        "The URL trimming helper used a regular expression that could be made to run slowly.",
        "0",
        "0.21.2",
    ),
    Advisory(
        "npm",
        "node-fetch",
        "CVE-2022-0235",
        "high",
        "Exposure of sensitive headers in node-fetch",
        "Authorization and cookie headers could be forwarded to a different origin on redirect.",
        "0",
        "2.6.7",
    ),
    Advisory(
        "pypi",
        "requests",
        "CVE-2023-32681",
        "medium",
        "Proxy-Authorization header leak in requests",
        "The library could send proxy credentials to a destination reached after a redirect.",
        "0",
        "2.31.0",
    ),
    Advisory(
        "pypi",
        "django",
        "CVE-2024-27351",
        "high",
        "Regular expression denial of service in django",
        "A crafted input could make the Truncator or wordwrap utilities consume excessive CPU.",
        "3.2",
        "3.2.25",
    ),
    Advisory(
        "pypi",
        "jinja2",
        "CVE-2024-22195",
        "medium",
        "Cross-site scripting through Jinja XML attributes",
        "Template rendering did not escape values placed inside XML attribute values.",
        "0",
        "3.1.3",
    ),
    Advisory(
        "pypi",
        "pyyaml",
        "CVE-2020-14343",
        "high",
        "Arbitrary code execution in PyYAML",
        "The full loader could construct arbitrary Python objects from untrusted YAML.",
        "0",
        "6.0",
    ),
    Advisory(
        "pypi",
        "flask",
        "CVE-2023-30861",
        "high",
        "Session cookie leak in flask",
        "A cached response could send one user's session cookie to another user.",
        "0",
        "2.3.2",
    ),
)

_VERSION_RE = re.compile(r"(\d+\.\d+(?:\.\d+)?(?:[-+][0-9A-Za-z.\-]+)?)")
_NORMALISE_RE = re.compile(r"[-_.]+")


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _normalise_package(name: str) -> str:
    return _NORMALISE_RE.sub("-", name.strip().lower())


def _extract_version(spec: str) -> str | None:
    """Take the first concrete version from a range like ^4.17.20 or >=2.31,<3."""
    match = _VERSION_RE.search(spec)
    return match.group(1) if match else None


def _detect_ecosystem(filename: str) -> str:
    name = PurePosixPath(filename).name.lower()
    if name == "package.json":
        return "npm"
    if name.startswith("requirements") and name.endswith(".txt"):
        return "pypi"
    raise UnsupportedDependencyFile(
        "Upload a package.json or a requirements.txt file; other manifests are not supported yet."
    )


def _parse_package_json(text: str) -> dict[str, dict[str, str]]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError("The package.json file is not valid JSON.") from exc
    if not isinstance(data, dict):
        raise ValueError("The package.json file must contain a JSON object.")

    packages: dict[str, dict[str, str]] = {}
    for section in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
        declared = data.get(section)
        if not isinstance(declared, dict):
            continue
        for name, spec in declared.items():
            declared_spec = str(spec)
            packages[_normalise_package(str(name))] = {
                "declared": declared_spec,
                "version": _extract_version(declared_spec) or "",
            }
    return packages


def _parse_requirements(text: str) -> dict[str, dict[str, str]]:
    packages: dict[str, dict[str, str]] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("-"):
            continue
        line = line.split("#", 1)[0].strip()
        line = line.split(";", 1)[0].strip()
        if not line:
            continue
        match = re.match(
            r"^(?P<name>[A-Za-z0-9][A-Za-z0-9_.\-]*)\s*(?:\[[^\]]*\])?\s*(?P<spec>.*)$",
            line,
        )
        if not match:
            continue
        name = _normalise_package(match.group("name"))
        spec = match.group("spec").strip()
        packages[name] = {
            "declared": spec or "unpinned",
            "version": _extract_version(spec) or "",
        }
    return packages


def _parse(filename: str, text: str) -> tuple[str, dict[str, dict[str, str]]]:
    ecosystem = _detect_ecosystem(filename)
    packages = _parse_package_json(text) if ecosystem == "npm" else _parse_requirements(text)
    return ecosystem, packages


def _matches(version: Version, advisory: Advisory) -> bool:
    try:
        lower = Version(advisory.introduced)
        upper = Version(advisory.fixed_version)
    except InvalidVersion:
        return False
    return lower <= version < upper


def match_advisories(
    ecosystem: str, packages: dict[str, dict[str, str]]
) -> tuple[list[DependencyFinding], list[str]]:
    findings: list[DependencyFinding] = []
    skipped: list[str] = []
    for package, declared in packages.items():
        raw_version = declared["version"]
        if not raw_version:
            skipped.append(f"{package}: no numeric version could be read from {declared['declared']}")
            continue
        try:
            version = Version(raw_version)
        except InvalidVersion:
            skipped.append(f"{package}: {raw_version} is not a version this snapshot understands")
            continue
        for advisory in ADVISORIES:
            if advisory.ecosystem != ecosystem or _normalise_package(advisory.package) != package:
                continue
            if not _matches(version, advisory):
                continue
            findings.append(
                DependencyFinding(
                    package=package,
                    ecosystem=ecosystem,
                    installed_version=raw_version,
                    declared=declared["declared"],
                    advisory_id=advisory.advisory_id,
                    severity=advisory.severity,
                    title=advisory.title,
                    detail=advisory.detail,
                    fixed_version=advisory.fixed_version,
                    remediation=(
                        f"Upgrade {package} from {raw_version} to {advisory.fixed_version} or later."
                    ),
                )
            )
    findings.sort(
        key=lambda finding: (
            {"high": 0, "medium": 1, "low": 2}.get(finding.severity, 3),
            finding.package,
        )
    )
    return findings, skipped


def scan_dependencies(filename: str, content: bytes) -> DependencyReport:
    if not content.strip():
        raise ValueError("The uploaded file is empty.")
    text = content.decode("utf-8", "replace")
    ecosystem, packages = _parse(filename, text)
    findings, skipped = match_advisories(ecosystem, packages)

    report_id = uuid.uuid4().hex
    now = _now()
    stored_name = Path(filename).name or "upload"
    payload = {
        "package_count": len(packages),
        "skipped": skipped,
        "findings": [finding.model_dump() for finding in findings],
    }
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO dependency_reports (id, scan_id, filename, ecosystem, findings_json, created_at)
            VALUES (?, NULL, ?, ?, ?, ?)
            """,
            (report_id, stored_name, ecosystem, json.dumps(payload), now),
        )
    return DependencyReport(
        id=report_id,
        scan_id=None,
        filename=stored_name,
        ecosystem=ecosystem,
        created_at=now,
        package_count=len(packages),
        skipped=skipped,
        findings=findings,
    )


def _to_report(row) -> DependencyReport:
    payload = json.loads(row["findings_json"])
    return DependencyReport(
        id=row["id"],
        scan_id=row["scan_id"],
        filename=row["filename"],
        ecosystem=row["ecosystem"],
        created_at=row["created_at"],
        package_count=int(payload.get("package_count", 0)),
        skipped=list(payload.get("skipped", [])),
        findings=[DependencyFinding(**item) for item in payload.get("findings", [])],
    )


def list_reports(limit: int = 20) -> list[DependencyReport]:
    with connect() as connection:
        rows = connection.execute(
            "SELECT * FROM dependency_reports ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [_to_report(row) for row in rows]


def get_report(report_id: str) -> DependencyReport | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT * FROM dependency_reports WHERE id = ?",
            (report_id,),
        ).fetchone()
    return _to_report(row) if row else None
