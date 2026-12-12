from copy import deepcopy
from datetime import datetime
import json
import subprocess

import pytest

from zero_scout import tool_review as tr
from zero_scout.tool_inventory import load_catalog
from zero_scout.cli import main
from zero_scout.local_input import read_local_yaml
from zero_scout.manifest import ROOT

FIXTURE = ROOT / "resources" / "local-fixtures" / "tool-review-example.yaml"


def fixture():
    return read_local_yaml(FIXTURE)


def test_review_counts_and_digest():
    data = fixture()
    result = tr.review_records(data)
    assert result["records_reviewed"] == 1
    assert result["records_not_supplied"] == len(load_catalog()["tools"]) - 1
    assert result["catalog_size"] == len(load_catalog()["tools"])
    assert result["declaration_counts"]["compatibility"]["unknown"] == 1
    assert result["input_sha256"] == tr.review_records(deepcopy(data))["input_sha256"]
    assert datetime.fromisoformat(result["recorded_at"]).utcoffset() is not None
    assert not result["independent_verification"]
    assert not result["authorization_granted"]
    assert result["execution"] == "not-integrated"


def test_different_declaration_changes_digest_and_preserves_conflict():
    data = fixture()
    original = tr.review_records(data)
    data["records"][0]["compatibility"] = "conflict"
    result = tr.review_records(data)
    assert result["input_sha256"] != original["input_sha256"]
    assert result["declaration_counts"]["compatibility"]["conflict"] == 1


@pytest.mark.parametrize("field,value", [
    ("id", "not-in-catalog"),
    ("release", ""),
    ("release", "x" * 513),
    ("reviewed_at", "2026-12-10T00:00:00"),
    ("health", "passed"),
    ("dependencies", []),
    ("source_ref", "bad\nvalue"),
    ("install_command", "ignored"),
    ("target", "not-supported"),
])
def test_invalid_review_fields_rejected(field, value):
    data = fixture()
    data["records"][0][field] = value
    with pytest.raises(ValueError):
        tr.review_records(data)


def test_duplicate_record_rejected():
    data = fixture()
    data["records"].append(deepcopy(data["records"][0]))
    with pytest.raises(ValueError, match="duplicate"):
        tr.review_records(data)


def test_empty_review_is_not_verification():
    result = tr.review_records({"schema_version": 1, "records": []})
    assert result["records_reviewed"] == 0
    assert result["records_not_supplied"] == len(load_catalog()["tools"])
    assert not result["independent_verification"]


def test_environment_and_review_do_not_launch_processes(monkeypatch, capsys):
    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected process launch")
    monkeypatch.setattr(subprocess, "Popen", forbidden)
    assert main(["tools-environment"]) == 0
    env = json.loads(capsys.readouterr().out)
    assert env["compatibility"] == "not-verified"
    assert env["scope"] == "local-observation-only"
    assert main(["tools-review", str(FIXTURE)]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report["records_reviewed"] == 1
    assert not report["authorization_granted"]


def test_invalid_cli_record_returns_nonzero(tmp_path, capsys):
    path = tmp_path / "invalid.yaml"
    path.write_text("schema_version: 1\nrecords: invalid\n")
    assert main(["tools-review", str(path)]) == 1
    assert "ERROR" in capsys.readouterr().err
