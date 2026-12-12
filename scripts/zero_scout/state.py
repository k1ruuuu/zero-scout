from __future__ import annotations

import json
import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path

from .review import review_bundle, require_text
from .schema_tools import inspect_structure, parse_timestamp

STATE_VERSION = 1
APPLICATION_ID = 1515409987
STATUS = ('inventory', 'in-review', 'ready-for-human-review')


def utc_timestamp(value):
    timestamp = parse_timestamp(value) if isinstance(value, datetime) else None
    if timestamp is None:
        raise ValueError('checkpoint contains a non-JSON value or a timestamp without a timezone')
    return timestamp.isoformat().replace('+00:00', 'Z')


def serialize(payload):
    return json.dumps(payload, sort_keys=True, separators=(',', ':'), allow_nan=False, default=utc_timestamp)


def open_db(path: Path, *, create: bool = False, readonly: bool = False):
    path = path.absolute()
    created = False
    if create:
        try:
            os.close(os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600))
            created = True
        except FileExistsError:
            pass
    if path.is_symlink() or not path.is_file():
        raise ValueError('checkpoint path must be a regular file')
    db = sqlite3.connect(f"{path.as_uri()}?mode={'ro' if readonly else 'rw'}", uri=True)
    try:
        if created:
            db.executescript(f'''
                BEGIN IMMEDIATE;
                CREATE TABLE checkpoints (revision INTEGER PRIMARY KEY, payload TEXT NOT NULL, digest TEXT NOT NULL);
                CREATE TABLE blobs (digest TEXT PRIMARY KEY, content BLOB NOT NULL);
                CREATE TABLE checkpoint_blobs (
                    revision INTEGER NOT NULL REFERENCES checkpoints(revision),
                    digest TEXT NOT NULL REFERENCES blobs(digest), PRIMARY KEY (revision, digest)
                );
                PRAGMA application_id = {APPLICATION_ID};
                PRAGMA user_version = {STATE_VERSION};
                COMMIT;
            ''')
        if (db.execute('PRAGMA application_id').fetchone()[0] != APPLICATION_ID or
                db.execute('PRAGMA user_version').fetchone()[0] != STATE_VERSION):
            raise ValueError('unsupported checkpoint database or state version')
        db.execute('PRAGMA foreign_keys = ON')
    except BaseException:
        db.close()
        raise
    return db


def save_checkpoint(path: Path, data, root: Path, *, expected_revision: int) -> dict:
    if expected_revision < 0:
        raise ValueError('expected revision cannot be negative')
    if (not isinstance(data, dict) or type(data.get('state_version')) is not int or
            data['state_version'] != STATE_VERSION or
            set(data) != {'state_version', 'engagement_id', 'progress', 'bundle'}):
        raise ValueError(f'checkpoint requires state_version {STATE_VERSION}, engagement_id, progress and bundle')
    errors = inspect_structure(data)
    if errors:
        raise ValueError('; '.join(errors))
    identifier = require_text(data, 'engagement_id')
    progress = data['progress']
    if (not isinstance(progress, dict) or set(progress) != {'status', 'pending'} or
            progress['status'] not in STATUS or not isinstance(progress['pending'], list) or
            any(not isinstance(item, str) or not item.strip() for item in progress['pending'])):
        raise ValueError('progress requires a review status and a list of pending review notes')
    fresh = review_bundle(data['bundle'], root) if expected_revision == 0 else None
    with closing(open_db(path, create=expected_revision == 0)) as db, db:
        db.execute('BEGIN IMMEDIATE')
        previous = read_record(db, None)
        current = previous['revision'] if previous else 0
        if current != expected_revision:
            raise ValueError(f'stale checkpoint: expected revision {expected_revision}, current revision is {current}')
        if previous and previous['engagement_id'] != identifier:
            raise ValueError('checkpoint belongs to a different engagement')
        if previous:
            copied = checkpoint_artifacts(db, previous)
            retained = {(row['id'], row['path'], row['sha256']): copied[row['sha256']]
                        for row in previous['bundle']['evidence']}
            review, blobs = review_bundle(data['bundle'], root, retained=retained)
        else:
            review, blobs = fresh
        payload = {
            'state_version': STATE_VERSION, 'revision': current + 1, 'engagement_id': identifier,
            'saved_at': utc_timestamp(datetime.now(timezone.utc)), 'progress': progress, 'bundle': review,
        }
        document = serialize(payload)
        db.execute('INSERT INTO checkpoints VALUES (?, ?, ?)', (current + 1, document, sha256(document.encode()).hexdigest()))
        for digest, content in blobs.items():
            db.execute('INSERT OR IGNORE INTO blobs VALUES (?, ?)', (digest, content))
            existing = db.execute('SELECT content FROM blobs WHERE digest = ?', (digest,)).fetchone()[0]
            if existing != content:
                raise ValueError('checkpoint evidence integrity mismatch')
            db.execute('INSERT INTO checkpoint_blobs VALUES (?, ?)', (current + 1, digest))
    return json.loads(document)


def read_record(db, revision: int | None):
    if revision is None:
        row = db.execute('SELECT revision, payload, digest FROM checkpoints ORDER BY revision DESC LIMIT 1').fetchone()
    else:
        row = db.execute('SELECT revision, payload, digest FROM checkpoints WHERE revision = ?', (revision,)).fetchone()
    if row is None:
        return None
    number, document, digest = row
    if sha256(document.encode()).hexdigest() != digest:
        raise ValueError('checkpoint metadata integrity mismatch')
    payload = json.loads(document)
    if payload['revision'] != number or payload['state_version'] != STATE_VERSION:
        raise ValueError('checkpoint metadata version or revision mismatch')
    return payload


def checkpoint_artifacts(db, payload: dict) -> dict[str, bytes]:
    expected = {row['sha256'] for row in payload['bundle']['evidence']}
    stored = {}
    for digest, content in db.execute('''
        SELECT r.digest, b.content FROM checkpoint_blobs r LEFT JOIN blobs b USING (digest)
        WHERE r.revision = ?
    ''', (payload['revision'],)):
        if not isinstance(content, bytes) or sha256(content).hexdigest() != digest:
            raise ValueError('checkpoint evidence integrity mismatch')
        stored[digest] = content
    if expected != set(stored):
        raise ValueError('checkpoint evidence index mismatch')
    return stored


def read_checkpoint(path: Path, revision: int | None = None, *, evidence_id: str | None = None):
    with closing(open_db(path, readonly=True)) as db:
        db.execute('BEGIN')
        payload = read_record(db, revision)
        if payload is None:
            raise ValueError('checkpoint revision not found')
        stored = checkpoint_artifacts(db, payload)
        if evidence_id is not None:
            for row in payload['bundle']['evidence']:
                if row['id'] == evidence_id:
                    return stored[row['sha256']]
            raise ValueError('checkpoint evidence ID not found')
    return payload
