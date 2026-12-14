"""Target persistence: creation, listing and the verification state machine."""

from __future__ import annotations

import sqlite3
import uuid
from datetime import UTC, datetime

from app.db import connect
from app.schemas import Challenge, Scan, Target, VerificationResult
from app.services.passive import risk_band
from app.services.verification import challenge_for, generate_token

DEMO_USER_ID = "user_demo"
DEMO_USER_NAME = "Demo Owner"
DEMO_USER_EMAIL = "owner@example.com"


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _ensure_demo_user(connection: sqlite3.Connection) -> None:
    connection.execute(
        "INSERT OR IGNORE INTO users (id, name, email, created_at) VALUES (?, ?, ?, ?)",
        (DEMO_USER_ID, DEMO_USER_NAME, DEMO_USER_EMAIL, _now()),
    )


def _row(connection: sqlite3.Connection, target_id: str) -> sqlite3.Row | None:
    return connection.execute("SELECT * FROM targets WHERE id = ?", (target_id,)).fetchone()


def to_target(row: sqlite3.Row) -> Target:
    state = row["verification_state"]
    return Target(
        id=row["id"],
        domain=row["domain"],
        method=row["verification_method"],
        state=state,
        token=row["verification_token"],
        created_at=row["created_at"],
        updated_at=row["updated_at"],
        verified_at=row["verified_at"],
        last_checked_at=row["last_checked_at"],
        verification_attempts=row["verification_attempts"],
        verification_error=row["verification_error"],
        challenge=Challenge(
            **challenge_for(row["domain"], row["verification_method"], row["verification_token"]),
        ),
        scan_blocked=state != "verified",
    )


def list_targets() -> list[Target]:
    with connect() as connection:
        rows = connection.execute("SELECT * FROM targets ORDER BY created_at DESC").fetchall()
    return [to_target(row) for row in rows]


def get_target(target_id: str) -> Target | None:
    with connect() as connection:
        row = _row(connection, target_id)
    return to_target(row) if row else None


def get_target_row(target_id: str) -> sqlite3.Row | None:
    with connect() as connection:
        return _row(connection, target_id)


def create_target(domain: str, method: str) -> Target:
    now = _now()
    target_id = uuid.uuid4().hex
    token = generate_token()
    with connect() as connection:
        _ensure_demo_user(connection)
        connection.execute(
            """
            INSERT INTO targets (
                id, user_id, domain, verification_method, verification_token,
                verification_state, verified_at, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, 'pending', NULL, ?, ?)
            """,
            (target_id, DEMO_USER_ID, domain, method, token, now, now),
        )
        row = _row(connection, target_id)
    return to_target(row)


def record_verification(target_id: str, verified: bool, message: str) -> VerificationResult | None:
    now = _now()
    with connect() as connection:
        row = _row(connection, target_id)
        if row is None:
            return None
        connection.execute(
            """
            UPDATE targets
               SET verification_state = ?,
                   verified_at = ?,
                   last_checked_at = ?,
                   verification_error = ?,
                   verification_attempts = verification_attempts + 1,
                   updated_at = ?
             WHERE id = ?
            """,
            (
                "verified" if verified else "failed",
                now if verified else None,
                now,
                None if verified else message,
                now,
                target_id,
            ),
        )
        updated = _row(connection, target_id)
    return VerificationResult(target=to_target(updated), verified=verified, message=message)


def _to_scan(row: sqlite3.Row) -> Scan:
    return Scan(
        id=row["id"],
        target_id=row["target_id"],
        status=row["status"],
        score=row["score"],
        grade=row["grade"],
        risk_band=risk_band(row["score"]),
        started_at=row["started_at"],
        finished_at=row["finished_at"],
        error=row["error"],
    )


def create_scan(target_id: str) -> Scan:
    scan_id = uuid.uuid4().hex
    now = _now()
    with connect() as connection:
        connection.execute(
            "INSERT INTO scans (id, target_id, status, started_at) VALUES (?, ?, 'queued', ?)",
            (scan_id, target_id, now),
        )
        row = connection.execute("SELECT * FROM scans WHERE id = ?", (scan_id,)).fetchone()
    return _to_scan(row)


def list_scans(target_id: str) -> list[Scan]:
    with connect() as connection:
        rows = connection.execute(
            "SELECT * FROM scans WHERE target_id = ? ORDER BY started_at DESC",
            (target_id,),
        ).fetchall()
    return [_to_scan(row) for row in rows]
