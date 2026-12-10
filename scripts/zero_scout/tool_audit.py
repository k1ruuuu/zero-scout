"""Local audit history of software review declarations, never an execution log.

Only aggregated review metadata is retained. Hash chaining detects corruption, not
a malicious writer able to rewrite the whole database. Retain the returned head
independently to detect replacement or truncation. Use a trusted local directory.
"""
from __future__ import annotations

from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3

from .tool_review import review_records

APP_ID = 1515409988
GENESIS = "0" * 64
MAX_RECORDS = 10000
DIGEST = re.compile(r"[a-f0-9]{64}")


def _canonical(value: dict) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _digest(payload: str) -> str:
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _open(path: Path, create: bool = False, *, readonly: bool = False):
    path = path.absolute()
    fresh = False
    if create:
        try:
            os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
            fresh = True
        except FileExistsError:
            pass
    if path.is_symlink() or not path.is_file():
        raise ValueError("audit path must be a regular file")
    db = sqlite3.connect(path.as_uri() + ("?mode=ro" if readonly else "?mode=rw"), uri=True)
    try:
        db.execute("PRAGMA trusted_schema=OFF")
        if fresh:
            db.executescript(f"""
                BEGIN IMMEDIATE;
                CREATE TABLE review_events (revision INTEGER PRIMARY KEY,
                    payload TEXT NOT NULL, digest TEXT NOT NULL);
                PRAGMA application_id={APP_ID};
                PRAGMA user_version=1;
                COMMIT;
            """)
        if (db.execute("PRAGMA application_id").fetchone()[0] != APP_ID or
                db.execute("PRAGMA user_version").fetchone()[0] != 1):
            raise ValueError("unsupported audit database")
    except BaseException:
        db.close()
        raise
    return db


def _verify(db) -> tuple[int, str]:
    revision, head = 0, GENESIS
    for number, payload, digest in db.execute(
            "SELECT revision,payload,digest FROM review_events ORDER BY revision"):
        if revision >= MAX_RECORDS or number != revision + 1:
            raise ValueError("audit revision sequence invalid or limit exceeded")
        if not isinstance(payload, str) or len(payload) > 32768 or _digest(payload) != digest:
            raise ValueError("audit event digest mismatch")
        event = json.loads(payload)
        if (not isinstance(event, dict) or event.get("revision") != number
                or event.get("previous_sha256") != head or
                set(event) != {"revision", "previous_sha256", "review"}):
            raise ValueError("audit chain mismatch")
        revision, head = number, digest
    return revision, head


def append_review(path: Path, data: object, *, expected_revision: int) -> dict:
    if type(expected_revision) is not int or not 0 <= expected_revision < MAX_RECORDS:
        raise ValueError("invalid expected audit revision")
    review = review_records(data)
    with closing(_open(path, create=expected_revision == 0)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        current, head = _verify(db)
        if current != expected_revision:
            raise ValueError("stale audit revision")
        event = {"revision": current + 1, "previous_sha256": head, "review": review}
        payload = _canonical(event)
        digest = _digest(payload)
        db.execute("INSERT INTO review_events VALUES (?, ?, ?)", (current + 1, payload, digest))
    return {"revision": current + 1, "head_sha256": digest,
            "status": "local-review-record-appended", "authorization_granted": False}


def verify_audit(path: Path, expected_head: str | None = None) -> dict:
    if expected_head is not None and (not isinstance(expected_head, str) or not DIGEST.fullmatch(expected_head)):
        raise ValueError("expected head must be a SHA-256 digest")
    with closing(_open(path, readonly=True)) as db:
        db.execute("BEGIN")
        revision, head = _verify(db)
    if expected_head is not None and head != expected_head:
        raise ValueError("audit head does not match external anchor")
    return {"revision": revision, "head_sha256": head,
            "status": "local-chain-consistent",
            "external_anchor_checked": expected_head is not None,
            "author_authenticated": False, "authorization_granted": False}
