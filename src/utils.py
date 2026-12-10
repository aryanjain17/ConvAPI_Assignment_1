"""Reusable validation and SQLite connection helpers."""
from __future__ import annotations

import re
import sqlite3
from pathlib import Path


def normalize_site_id(site_id: str) -> str:
    """Return a trimmed, uppercase site identifier."""
    return site_id.strip().upper()


def is_valid_site_id(site_id: str) -> bool:
    """Check that a site identifier uses the supported format."""
    return re.fullmatch(r"[A-Z0-9_-]{3,30}", normalize_site_id(site_id)) is not None


def is_valid_check_status(status: str) -> bool:
    """Check whether a check status is supported by the workflow."""
    return status.strip().upper() in {"PASS", "FAIL", "PENDING"}


def has_evidence(evidence: str) -> bool:
    """Return whether an evidence reference contains non-whitespace text."""
    return bool(evidence.strip())


def connect_database(db_path: Path | str) -> sqlite3.Connection:
    """Open a SQLite connection that returns rows by column name."""
    connection = sqlite3.connect(str(db_path))
    connection.row_factory = sqlite3.Row
    return connection
