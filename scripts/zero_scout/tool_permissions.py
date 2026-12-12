"""Local permission ledger. Default deny for every action not explicitly granted."""
from __future__ import annotations

from contextlib import closing
from datetime import datetime, timezone
import os
import re
from pathlib import Path
import sqlite3

APP_ID = 1515409991
ACTIONS = ("select", "install", "update", "rollback", "mcp-call", "host-check",
           "harvest", "refresh", "benchmark")


def _open(path: Path, *, create: bool = False, readonly: bool = False):
    path = path.absolute()
    fresh = False
    if create:
        try:
            os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
            fresh = True
        except FileExistsError:
            pass
    if path.is_symlink() or not path.is_file():
        raise ValueError("permission path must be a regular file")
    db = sqlite3.connect(path.as_uri() + ("?mode=ro" if readonly else "?mode=rw"), uri=True)
    try:
        if fresh:
            db.executescript("""
                BEGIN IMMEDIATE;
                CREATE TABLE grants (tool_id TEXT NOT NULL, action TEXT NOT NULL,
                    scope_ref TEXT NOT NULL, granted_by TEXT NOT NULL,
                    granted_at TEXT NOT NULL, expires_at TEXT,
                    PRIMARY KEY (tool_id, action, scope_ref));
                PRAGMA application_id=1515409991;
                PRAGMA user_version=1;
                COMMIT;
            """)
        if (db.execute("PRAGMA application_id").fetchone()[0] != APP_ID
                or db.execute("PRAGMA user_version").fetchone()[0] != 1):
            raise ValueError("unsupported permission database")
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("PRAGMA foreign_keys=ON")
    except BaseException:
        db.close()
        raise
    return db


def _timestamp(value: str) -> str:
    if not isinstance(value, str):
        raise ValueError("timestamps must be strings")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.utcoffset() is None:
        raise ValueError("timestamps require a timezone")
    return parsed.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def grant(path: Path, record: dict) -> dict:
    required = {"tool_id", "action", "scope_ref", "granted_by", "granted_at"}
    if not isinstance(record, dict) or set(record) - {"expires_at", "recipe_digest"} != required:
        raise ValueError(f"grant requires {sorted(required)}")
    if record["action"] not in ACTIONS:
        raise ValueError("unknown permission action")
    for key in ("tool_id", "scope_ref", "granted_by"):
        if not isinstance(record[key], str) or not record[key].strip():
            raise ValueError(f"{key} must be a nonempty string")
    digest = record.get("recipe_digest")
    if digest is not None and (not isinstance(digest, str) or not re.fullmatch(r"[a-f0-9]{64}", digest)):
        raise ValueError("recipe_digest must be a lowercase SHA-256")
    expiry = _timestamp(record["expires_at"]) if "expires_at" in record else None
    issued = _timestamp(record["granted_at"])
    if expiry is not None and datetime.fromisoformat(expiry.replace("Z", "+00:00")) < datetime.fromisoformat(issued.replace("Z", "+00:00")):
        raise ValueError("expiry precedes grant start")
    with closing(_open(path, create=not path.exists())) as db, db:
        if "recipe_digest" not in {row[1] for row in db.execute("PRAGMA table_info(grants)")}:
            db.execute("ALTER TABLE grants ADD COLUMN recipe_digest TEXT")
        db.execute(
            "INSERT OR REPLACE INTO grants (tool_id, action, scope_ref, granted_by, granted_at, expires_at, recipe_digest) VALUES (?,?,?,?,?,?,?)",
            (record["tool_id"], record["action"], record["scope_ref"],
             record["granted_by"], issued, expiry, digest),
        )
    return {"status": "grant-recorded", "tool_id": record["tool_id"], "action": record["action"]}


def allows(path: Path, tool_id: str, action: str, scope_ref: str, *, at: datetime | None = None, recipe_digest: str | None = None) -> bool:
    if not path.is_file() or action not in ACTIONS:
        return False
    now = at or datetime.now(timezone.utc)
    if now.utcoffset() is None:
        raise ValueError("evaluation time requires a timezone")
    now = now.astimezone(timezone.utc)
    with closing(_open(path, readonly=True)) as db:
        has_digest = "recipe_digest" in {row[1] for row in db.execute("PRAGMA table_info(grants)")}
        if recipe_digest is not None and not has_digest:
            return False
        fields = "granted_at, expires_at, recipe_digest" if has_digest else "granted_at, expires_at, NULL"
        row = db.execute(
            f"SELECT {fields} FROM grants WHERE tool_id=? AND action=? AND scope_ref=?",
            (tool_id, action, scope_ref),
        ).fetchone()
    if row is None or (recipe_digest is not None and row[2] != recipe_digest):
        return False
    if now < datetime.fromisoformat(row[0].replace("Z", "+00:00")):
        return False
    return row[1] is None or now <= datetime.fromisoformat(row[1].replace("Z", "+00:00"))


def list_grants(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    with closing(_open(path, readonly=True)) as db:
        fields = ["tool_id", "action", "scope_ref", "granted_by", "granted_at", "expires_at"]
        if "recipe_digest" in {row[1] for row in db.execute("PRAGMA table_info(grants)")}:
            fields.append("recipe_digest")
        columns = ", ".join(fields)
        return [dict(zip(fields, row)) for row in db.execute(
            f"SELECT {columns} FROM grants ORDER BY tool_id, action")]
