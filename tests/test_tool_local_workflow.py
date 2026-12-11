from copy import deepcopy
from hashlib import sha256
import json
import subprocess

import pytest

from zero_scout.cli import main
from zero_scout.local_input import read_local_yaml
from zero_scout.manifest import ROOT
from zero_scout.tool_local_workflow import connector_review, manifest_digest, platform_review, run_local_review
from zero_scout.tool_verify import verify_release_declarations

FIX = ROOT / "resources/local-fixtures"


def manifest(tmp_path):
    items = []
    for name, kind in (("tool-review-example.yaml", "software-review"),
                       ("tool-release-example.yaml", "release-declaration"),
                       ("sbom-example.json", "local-sbom"),
                       ("connector-review-example.yaml", "connector-review")):
        raw = (FIX / name).read_bytes()
        (tmp_path / name).write_bytes(raw)
        items.append({"id": kind, "kind": kind, "path": name,
                      "sha256": sha256(raw).hexdigest()})
    return {"schema_version": 1, "purpose": "offline-software-assurance", "inputs": items}


@pytest.mark.parametrize("os_name,arch,state", [
    ("Linux", "AMD64", "declared-host-match"),
    ("Windows", "AMD64", "declared-host-mismatch"),
    ("Linux", "aarch64", "declared-host-mismatch"),
])
def test_declared_platform_match(os_name, arch, state):
    result = platform_review(read_local_yaml(FIX / "tool-release-example.yaml"), os_name=os_name, architecture=arch)
    assert result["records"][0]["state"] == state
    assert not result["binary_compatibility_verified"]


def test_unknown_platform_is_not_match():
    data = read_local_yaml(FIX / "tool-release-example.yaml")
    data["records"][0]["platform"] = "other"
    assert platform_review(data)["records"][0]["state"] == "unknown"


def test_release_extra_fields_rejected():
    data = read_local_yaml(FIX / "tool-release-example.yaml")
    data["records"][0]["unexpected"] = "extra"
    assert verify_release_declarations(data)["status"] == "rejected"


def test_connector_is_not_live():
    result = connector_review(read_local_yaml(FIX / "connector-review-example.yaml"))
    assert not result["connection_verified"]
    assert not result["permission_enforced"]
    assert result["documented_review_count"] == 0


@pytest.mark.parametrize("field,value", [("transport", "unrecognized"), ("permission_reviewed", 1),
                                        ("local_binding_reviewed", "true"), ("url", "unwanted")])
def test_invalid_connector(field, value):
    data = read_local_yaml(FIX / "connector-review-example.yaml")
    data[field] = value
    with pytest.raises(ValueError):
        connector_review(data)


def test_local_workflow_uses_fixed_readers(tmp_path, monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected external process")
    monkeypatch.setattr(subprocess, "Popen", forbidden)
    data = manifest(tmp_path)
    result = run_local_review(data, tmp_path, approved_digest=manifest_digest(data))
    assert len(result["results"]) == 4
    assert not result["external_tools_invoked"]
    assert not result["authorization_granted"]


def test_manifest_digest_and_cli(tmp_path, capsys):
    data = manifest(tmp_path)
    path = tmp_path / "review.json"
    path.write_text(json.dumps(data))
    assert main(["tools-local-digest", str(path)]) == 0
    digest = capsys.readouterr().out.strip()
    assert main(["tools-local-review", str(path), "--approved-digest", digest]) == 0
    assert json.loads(capsys.readouterr().out)["status"] == "local-review-completed"


def test_unapproved_manifest(tmp_path):
    data = manifest(tmp_path)
    with pytest.raises(ValueError, match="approved digest"):
        run_local_review(data, tmp_path, approved_digest="0"*64)


def test_changed_file_fails(tmp_path):
    data = manifest(tmp_path)
    (tmp_path / "sbom-example.json").write_text("{}")
    with pytest.raises(ValueError, match="digest mismatch"):
        run_local_review(data, tmp_path, approved_digest=manifest_digest(data))


@pytest.mark.parametrize("field,value", [("kind","execute"), ("path","../outside.yaml"),
                                        ("path","https://example.invalid"), ("command","unwanted")])
def test_reject_unsupported_input(tmp_path, field, value):
    data = manifest(tmp_path)
    data["inputs"][0][field] = value
    with pytest.raises(ValueError):
        run_local_review(data, tmp_path, approved_digest=manifest_digest(data))


def test_symlink_refused(tmp_path):
    data = manifest(tmp_path)
    path = tmp_path / "tool-review-example.yaml"
    actual = tmp_path / "actual.yaml"
    path.rename(actual)
    path.symlink_to(actual)
    with pytest.raises(ValueError, match="symlink"):
        run_local_review(data, tmp_path, approved_digest=manifest_digest(data))

def test_unknown_host_platform_is_not_mismatch():
    data = read_local_yaml(FIX / "tool-release-example.yaml")
    assert platform_review(data, os_name="Unknown", architecture="x86_64")["records"][0]["state"] == "unknown"


def test_resource_manifest_input(tmp_path):
    data = manifest(tmp_path)
    raw = b"synthetic note"
    (tmp_path / "note.txt").write_bytes(raw)
    resources = {"schema_version": 1, "reviewed_at": "2026-12-10T00:00:00Z",
                 "resources": [{"id": "note", "kind": "documentation", "path": "note.txt",
                                "sha256": sha256(raw).hexdigest(), "source_ref": "synthetic",
                                "license_ref": "synthetic", "revision": "1"}]}
    encoded = json.dumps(resources).encode()
    (tmp_path / "resources.json").write_bytes(encoded)
    data["inputs"].append({"id": "resources", "kind": "resource-manifest",
                           "path": "resources.json", "sha256": sha256(encoded).hexdigest()})
    result = run_local_review(data, tmp_path, approved_digest=manifest_digest(data))
    assert result["results"][-1]["summary"]["count"] == 1
    (tmp_path / "note.txt").write_text("changed")
    with pytest.raises(ValueError, match="digest mismatch"):
        run_local_review(data, tmp_path, approved_digest=manifest_digest(data))
