"""SQLite storage for targets, scans, findings and reports.

The schema is created on start. Verification state and scan results live here,
not in the web client, so the API stays the source of truth.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from app.config import get_settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS targets (
    id TEXT PRIMARY KEY,
    user_id TEXT NOT NULL,
    domain TEXT NOT NULL,
    verification_method TEXT NOT NULL,
    verification_token TEXT NOT NULL,
    verification_state TEXT NOT NULL DEFAULT 'pending',
    verified_at TEXT,
    verification_attempts INTEGER NOT NULL DEFAULT 0,
    last_checked_at TEXT,
    verification_error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_targets_user ON targets(user_id, created_at);

CREATE TABLE IF NOT EXISTS scans (
    id TEXT PRIMARY KEY,
    target_id TEXT NOT NULL,
    status TEXT NOT NULL,
    score INTEGER,
    grade TEXT,
    started_at TEXT NOT NULL,
    finished_at TEXT,
    error TEXT,
    FOREIGN KEY (target_id) REFERENCES targets(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_scans_target ON scans(target_id, started_at);

CREATE TABLE IF NOT EXISTS checks (
    id TEXT PRIMARY KEY,
    scan_id TEXT NOT NULL,
    category TEXT NOT NULL,
    name TEXT NOT NULL,
    status TEXT NOT NULL,
    summary TEXT NOT NULL,
    detail TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (scan_id) REFERENCES scans(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_checks_scan ON checks(scan_id, category);

CREATE TABLE IF NOT EXISTS findings (
    id TEXT PRIMARY KEY,
    scan_id TEXT NOT NULL,
    check_id TEXT,
    title TEXT NOT NULL,
    severity TEXT NOT NULL,
    category TEXT NOT NULL,
    evidence TEXT NOT NULL,
    remediation TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (scan_id) REFERENCES scans(id) ON DELETE CASCADE,
    FOREIGN KEY (check_id) REFERENCES checks(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_findings_scan ON findings(scan_id, severity);

CREATE TABLE IF NOT EXISTS finding_explanations (
    id TEXT PRIMARY KEY,
    finding_id TEXT NOT NULL,
    provider TEXT NOT NULL,
    body TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (finding_id) REFERENCES findings(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS dependency_reports (
    id TEXT PRIMARY KEY,
    scan_id TEXT,
    filename TEXT NOT NULL,
    ecosystem TEXT NOT NULL,
    findings_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (scan_id) REFERENCES scans(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS reports (
    id TEXT PRIMARY KEY,
    scan_id TEXT NOT NULL,
    format TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (scan_id) REFERENCES scans(id) ON DELETE CASCADE
);
"""


def database_path() -> Path:
    path = Path(get_settings().database_path)
    if not path.is_absolute():
        path = Path(__file__).resolve().parent.parent / path
    return path


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


TARGET_COLUMNS = {
    "verification_attempts": "INTEGER NOT NULL DEFAULT 0",
    "last_checked_at": "TEXT",
    "verification_error": "TEXT",
}


def _ensure_columns(connection: sqlite3.Connection) -> None:
    existing = {row["name"] for row in connection.execute("PRAGMA table_info(targets)")}
    for name, ddl in TARGET_COLUMNS.items():
        if name not in existing:
            connection.execute(f"ALTER TABLE targets ADD COLUMN {name} {ddl}")


def init_db() -> None:
    with connect() as connection:
        connection.executescript(SCHEMA)
        _ensure_columns(connection)
