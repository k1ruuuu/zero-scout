import hashlib
import subprocess

import pytest

from zero_scout.tool_resources import verify_resources


def fixture(tmp_path):
    content = b"synthetic local review note"
    (tmp_path / "note.txt").write_bytes(content)
    return {"schema_version": 1, "reviewed_at": "2026-12-10T00:00:00Z", "resources": [
        {"id": "note", "kind": "synthetic-fixture", "path": "note.txt",
         "sha256": hashlib.sha256(content).hexdigest(), "source_ref": "synthetic",
         "license_ref": "synthetic", "revision": "1"}]}


def test_local_digest_check_does_not_execute(tmp_path, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected process execution")
    monkeypatch.setattr(subprocess, "Popen", forbidden)
    result = verify_resources(fixture(tmp_path), tmp_path)
    assert result["count"] == 1
    assert not result["publisher_authenticated"]
    assert not result["authorization_granted"]
    assert result["execution"] == "not-integrated"


@pytest.mark.parametrize("key,value", [
    ("path", "../note.txt"), ("path", "/tmp/note.txt"),
    ("path", "https://example.invalid/note"), ("sha256", "0" * 64),
    ("kind", "payload"), ("id", ""), ("command", "unsupported")
])
def test_invalid_manifest(tmp_path, key, value):
    data = fixture(tmp_path)
    data["resources"][0][key] = value
    with pytest.raises(ValueError):
        verify_resources(data, tmp_path)


def test_duplicate_resource_path(tmp_path):
    data = fixture(tmp_path)
    data["resources"].append({**data["resources"][0], "id": "second"})
    with pytest.raises(ValueError, match="duplicate"):
        verify_resources(data, tmp_path)


def test_modified_resource_fails(tmp_path):
    data = fixture(tmp_path)
    (tmp_path / "note.txt").write_text("changed")
    with pytest.raises(ValueError, match="digest mismatch"):
        verify_resources(data, tmp_path)
