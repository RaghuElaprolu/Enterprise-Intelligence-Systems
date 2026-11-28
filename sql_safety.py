from __future__ import annotations
import re
import sqlite3
from pathlib import Path

FORBIDDEN = re.compile(r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|ATTACH|DETACH|PRAGMA|VACUUM|REINDEX)\b", re.I)

def validate_readonly_sql(sql: str, db_path: str | Path) -> tuple[bool, str]:
    candidate = sql.strip()
    if not candidate:
        return False, "SQL is empty"
    # Permit one optional trailing semicolon; reject additional statements.
    normalized = candidate[:-1].strip() if candidate.endswith(";") else candidate
    if ";" in normalized:
        return False, "Multiple SQL statements are not allowed"
    if not re.match(r"^(SELECT|WITH)\b", normalized, re.I):
        return False, "Only SELECT or read-only WITH queries are allowed"
    if FORBIDDEN.search(normalized):
        return False, "Write or administrative SQL keyword detected"
    try:
        uri = f"file:{Path(db_path).resolve().as_posix()}?mode=ro"
        conn = sqlite3.connect(uri, uri=True)
        try:
            conn.execute("EXPLAIN QUERY PLAN " + normalized)
        finally:
            conn.close()
    except sqlite3.Error as exc:
        return False, f"SQL parse/schema validation failed: {exc}"
    return True, "SQL passed read-only and schema validation"

def execute_readonly_sql(sql: str, db_path: str | Path) -> list[dict]:
    valid, message = validate_readonly_sql(sql, db_path)
    if not valid:
        raise ValueError(message)
    uri = f"file:{Path(db_path).resolve().as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    conn.row_factory = sqlite3.Row
    try:
        return [dict(row) for row in conn.execute(sql).fetchall()]
    finally:
        conn.close()
