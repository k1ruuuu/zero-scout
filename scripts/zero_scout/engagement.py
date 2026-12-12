"""Persistent local engagement memory. No agent runtime or external action."""
from __future__ import annotations

from datetime import datetime, timezone
import os
from pathlib import Path
import sqlite3

APP_ID = 1515409997
EVENTS = ("phase", "decision", "evidence", "handoff", "checkpoint", "note")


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
        raise ValueError("memory path must be a regular file")
    db = sqlite3.connect(path.as_uri() + ("?mode=ro" if readonly else "?mode=rw"), uri=True)
    try:
        if fresh:
            db.executescript("""
                BEGIN IMMEDIATE;
                CREATE TABLE events (sequence INTEGER PRIMARY KEY, event TEXT NOT NULL,
                    phase TEXT NOT NULL, ref TEXT NOT NULL, detail TEXT NOT NULL,
                    recorded_at TEXT NOT NULL);
                PRAGMA application_id=1515409997;
                PRAGMA user_version=1;
                COMMIT;
            """)
        if (db.execute("PRAGMA application_id").fetchone()[0] != APP_ID
                or db.execute("PRAGMA user_version").fetchone()[0] != 1):
            raise ValueError("unsupported engagement memory")
    except BaseException:
        db.close()
        raise
    return db


def _text(value: str, field: str) -> str:
    if not isinstance(value, str) or not 0 < len(value) <= 512 or not value.strip():
        raise ValueError(f"{field} must be a nonempty bounded string")
    return value.strip()


def record(path: Path, event: dict) -> dict:
    if not isinstance(event, dict) or set(event) != {"event", "phase", "ref", "detail"}:
        raise ValueError("event requires event, phase, ref and detail")
    if event["event"] not in EVENTS:
        raise ValueError("unknown event type")
    values = tuple(_text(event[key], key) for key in ("event", "phase", "ref", "detail"))
    stamp = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    with _open(path, create=not path.exists()) as db, db:
        sequence = db.execute("SELECT COALESCE(MAX(sequence),0)+1 FROM events").fetchone()[0]
        db.execute("INSERT INTO events VALUES (?,?,?,?,?,?)", (sequence, *values, stamp))
    return {"sequence": sequence, "status": "memory-event-recorded"}


def resume(path: Path, *, after: int = 0, event: str | None = None) -> dict:
    if after < 0:
        raise ValueError("after must be nonnegative")
    if event is not None and event not in EVENTS:
        raise ValueError("unknown event type")
    rows = []
    if path.is_file():
        with _open(path, readonly=True) as db:
            query = "SELECT sequence,event,phase,ref,detail,recorded_at FROM events WHERE sequence>?"
            params: list[object] = [after]
            if event:
                query += " AND event=?"
                params.append(event)
            query += " ORDER BY sequence"
            for row in db.execute(query, params):
                rows.append(dict(zip(("sequence", "event", "phase", "ref", "detail", "recorded_at"), row)))
    return {"schema_version": 1, "after": after, "events": rows,
            "last_sequence": rows[-1]["sequence"] if rows else after,
            "authorization_granted": False}
