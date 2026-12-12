import sqlite3
from pathlib import Path
from contextlib import closing

import pytest

from zero_scout.tool_audit import append_review, verify_audit
from zero_scout.local_input import read_local_yaml
from zero_scout.manifest import ROOT

FIXTURE = ROOT / "resources/local-fixtures/tool-review-example.yaml"


def data():
    return read_local_yaml(FIXTURE)


def test_append_and_verify(tmp_path):
    db = tmp_path / "audit.sqlite3"
    first = append_review(db, data(), expected_revision=0)
    second = append_review(db, data(), expected_revision=1)
    assert first["revision"] == 1
    assert second["revision"] == 2
    assert first["head_sha256"] != second["head_sha256"]
    report = verify_audit(db, second["head_sha256"])
    assert report["revision"] == 2
    assert report["external_anchor_checked"]
    assert not report["author_authenticated"]
    assert not report["authorization_granted"]
    with closing(sqlite3.connect(db)) as con:
        payload = con.execute("SELECT payload FROM review_events WHERE revision=1").fetchone()[0]
    assert "synthetic-source-record" not in payload


def test_stale_revision(tmp_path):
    db = tmp_path / "audit.sqlite3"
    append_review(db, data(), expected_revision=0)
    with pytest.raises(ValueError, match="stale"):
        append_review(db, data(), expected_revision=0)


def test_tampered_event(tmp_path):
    db = tmp_path / "audit.sqlite3"
    append_review(db, data(), expected_revision=0)
    with closing(sqlite3.connect(db)) as con, con:
        con.execute("UPDATE review_events SET payload='{}' WHERE revision=1")
    with pytest.raises(ValueError, match="digest"):
        verify_audit(db)


def test_deleted_tail_detected_by_external_anchor(tmp_path):
    db = tmp_path / "audit.sqlite3"
    append_review(db, data(), expected_revision=0)
    second = append_review(db, data(), expected_revision=1)
    with closing(sqlite3.connect(db)) as con, con:
        con.execute("DELETE FROM review_events WHERE revision=2")
    with pytest.raises(ValueError, match="anchor"):
        verify_audit(db, second["head_sha256"])


def test_unrelated_database_not_overwritten(tmp_path):
    db = tmp_path / "other.sqlite3"
    with closing(sqlite3.connect(db)) as con, con:
        con.execute("CREATE TABLE unrelated (x INTEGER)")
    with pytest.raises(ValueError, match="unsupported"):
        append_review(db, data(), expected_revision=0)


def test_invalid_record_does_not_create_db(tmp_path):
    db = tmp_path / "audit.sqlite3"
    with pytest.raises(ValueError):
        append_review(db, {}, expected_revision=0)
    assert not db.exists()


def test_invalid_anchor(tmp_path):
    db = tmp_path / "audit.sqlite3"
    append_review(db, data(), expected_revision=0)
    with pytest.raises(ValueError, match="SHA-256"):
        verify_audit(db, "bad")
