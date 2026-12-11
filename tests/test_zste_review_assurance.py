"""Offline regressions: rejected inputs must not start external processes."""
from datetime import datetime, timezone
import json

import pytest

from zero_scout import tool_audit, tool_hosts, tool_mcp, tool_normalize, tool_permissions, tool_verify
from zero_scout.local_input import read_local_yaml
from zero_scout.manifest import ROOT
from zero_scout.findings import schema


def test_missing_database_denies_host_and_mcp(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected process start")
    monkeypatch.setattr(tool_hosts.subprocess, "run", forbidden)
    monkeypatch.setattr(tool_mcp.subprocess, "Popen", forbidden)
    report = tool_hosts.check_hosts({"schema_version": 1, "hosts": [
        {"id": "synthetic", "command": ["unused"], "expected": "unused"}]}, scope="local")
    assert report["results"][0]["status"] == "permission-denied"
    with pytest.raises(ValueError, match="permission denied"):
        tool_mcp.guarded_call({}, scope="local", name="unused", arguments={})


def grant_record():
    return {"tool_id": "synthetic", "action": "select", "scope_ref": "local",
            "granted_by": "reviewer", "granted_at": "2030-01-01T00:00:00Z",
            "expires_at": "2030-01-02T00:00:00Z"}


def test_grant_time_window(tmp_path):
    db = tmp_path / "permission.sqlite3"
    tool_permissions.grant(db, grant_record())
    def allowed(day):
        return tool_permissions.allows(db, "synthetic", "select", "local",
            at=datetime(2030, 1, day, tzinfo=timezone.utc))
    assert allowed(1)
    assert allowed(2)
    assert not allowed(3)
    assert not tool_permissions.allows(db, "synthetic", "select", "local",
        at=datetime(2029, 12, 31, tzinfo=timezone.utc))


def test_invalid_grant_window(tmp_path):
    record = grant_record()
    record["expires_at"] = "2029-01-01T00:00:00Z"
    with pytest.raises(ValueError, match="precedes"):
        tool_permissions.grant(tmp_path / "permission.sqlite3", record)


@pytest.mark.parametrize("state,confidence", [("confirmed","confirmed"),("submitted","confirmed"),("candidate","confirmed")])
def test_import_cannot_claim_confirmation(state, confidence):
    source = {"findings": [{"status": state, "confidence": confidence}]}
    with pytest.raises(ValueError, match="unconfirmed"):
        tool_normalize.normalize(source, {"schema_version": 1, "fields": {"status":"status","confidence":"confidence"}})


def test_unknown_mapping_field_rejected():
    with pytest.raises(ValueError, match="unsupported"):
        tool_normalize.normalize({"findings":[{}]}, {"schema_version":1,"fields":{"unknown":"x"}})


def test_duplicate_json_rejected(tmp_path):
    path = tmp_path / "input.json"
    path.write_text('{"findings":[],"findings":[]}')
    with pytest.raises(ValueError, match="duplicate"):
        tool_normalize.load_json(path)


def test_release_rejects_unknown_fields_and_does_not_emit_verified_ids():
    data = read_local_yaml(ROOT / "resources/local-fixtures/tool-release-example.yaml")
    data["records"][0]["unexpected"] = "synthetic"
    report = tool_verify.verify_release_declarations(data)
    assert report["status"] == "rejected"
    assert not report["verified_ids"]


def test_attestation_never_overwrites_existing_file(tmp_path):
    db = tmp_path / "audit.sqlite3"
    data = read_local_yaml(ROOT / "resources/local-fixtures/tool-review-example.yaml")
    tool_audit.append_review(db, data, expected_revision=0)
    existing = tmp_path / "existing.txt"
    existing.write_text("preserve me")
    for path in (db, existing):
        with pytest.raises(ValueError, match="new file"):
            tool_audit.attest_audit(db, key="synthetic-key-123456789", attestation_path=path)
    assert existing.read_text() == "preserve me"
    assert tool_audit.verify_audit(db)["revision"] == 1
