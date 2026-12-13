"""Demo targets and completed scans for the report surface.

Three verified targets with completed scans and one pending target make both the
happy path and the scan block visible from a clean clone. Synthetic data only.
"""

from __future__ import annotations

from datetime import UTC, datetime

from app.config import get_settings
from app.db import connect
from app.services import dependencies as dependency_service
from app.services import passive
from app.services import targets as target_service
from app.services.targets import DEMO_USER_EMAIL, DEMO_USER_ID, DEMO_USER_NAME

SEED_TARGETS: tuple[dict[str, str], ...] = (
    {
        "id": "target_maison",
        "domain": "maison-store.example",
        "method": "dns_txt",
        "token": "sc-demo-maison-verify",
        "state": "verified",
    },
    {
        "id": "target_northwind",
        "domain": "northwind-studio.example",
        "method": "http_file",
        "token": "sc-demo-northwind-verify",
        "state": "verified",
    },
    {
        "id": "target_harbour",
        "domain": "harbour-clinic.example",
        "method": "dns_txt",
        "token": "sc-demo-harbour-verify",
        "state": "verified",
    },
    {
        "id": "target_staging",
        "domain": "staging.harbour-clinic.example",
        "method": "dns_txt",
        "token": "sc-demo-staging-verify",
        "state": "pending",
    },
)


SAMPLE_PACKAGE_JSON = """{
  "name": "harbour-clinic-storefront",
  "private": true,
  "dependencies": {
    "axios": "0.21.1",
    "express": "4.17.1",
    "lodash": "4.17.20",
    "minimist": "1.2.5"
  },
  "devDependencies": {
    "node-fetch": "2.6.6"
  }
}
"""


def _seed_dependency_demo() -> None:
    with connect() as connection:
        count = connection.execute("SELECT COUNT(*) FROM dependency_reports").fetchone()[0]
    if count:
        return
    dependency_service.scan_dependencies("package.json", SAMPLE_PACKAGE_JSON.encode())


def seed_demo_data() -> None:
    if not get_settings().seed_demo:
        return
    _seed_dependency_demo()
    now = datetime.now(UTC).isoformat()
    verified: list[tuple[str, str]] = []
    with connect() as connection:
        connection.execute(
            "INSERT OR IGNORE INTO users (id, name, email, created_at) VALUES (?, ?, ?, ?)",
            (DEMO_USER_ID, DEMO_USER_NAME, DEMO_USER_EMAIL, now),
        )
        count = connection.execute("SELECT COUNT(*) FROM targets").fetchone()[0]
        if count:
            return
        for target in SEED_TARGETS:
            verified_at = now if target["state"] == "verified" else None
            connection.execute(
                """
                INSERT INTO targets (
                    id, user_id, domain, verification_method, verification_token,
                    verification_state, verified_at, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    target["id"],
                    DEMO_USER_ID,
                    target["domain"],
                    target["method"],
                    target["token"],
                    target["state"],
                    verified_at,
                    now,
                    now,
                ),
            )
            if target["state"] == "verified":
                verified.append((target["id"], target["domain"]))

    for target_id, domain in verified:
        scan = target_service.create_scan(target_id)
        passive.run_scan(scan.id, domain)
