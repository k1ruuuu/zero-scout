from copy import deepcopy
import json
import subprocess

import pytest

from zero_scout import tool_assurance as ta
from zero_scout.cli import main
from zero_scout.local_input import read_local_yaml
from zero_scout.manifest import ROOT

REVIEW = ROOT / "resources/local-fixtures/tool-review-example.yaml"
BOM = ROOT / "resources/local-fixtures/sbom-example.json"


def test_doctor_checks_own_runtime(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("unexpected process launch")
    monkeypatch.setattr(subprocess, "Popen", forbidden)
    result = ta.doctor()
    assert result["checks"]["yaml_loader"]
    assert result["checks"]["sqlite_transaction"]
    assert result["checks"]["repository_integrity"]
    assert result["scope"] == "zero-scout-own-runtime-only"
    assert not result["third_party_tool_health_verified"]
    assert not result["authorization_granted"]


def test_doctor_reports_missing_version_requirement(monkeypatch, capsys):
    monkeypatch.setattr(ta.yaml, "__version__", "5.4.1")
    assert main(["tools-doctor"]) == 1
    report = json.loads(capsys.readouterr().out)
    assert not report["checks"]["pyyaml_minimum"]


def test_doctor_reports_registry_error(monkeypatch):
    monkeypatch.setattr(ta, "validate", lambda: ["synthetic error"])
    report = ta.doctor()
    assert report["status"] == "failed"
    assert report["repository_error_count"] == 1


def test_review_diff_does_not_change_installation():
    before = read_local_yaml(REVIEW)
    after = deepcopy(before)
    after["records"][0]["release"] = "synthetic-new-release"
    report = ta.diff_reviews(before, after)
    assert report["changed"] == [{"id": "pandoc", "changed_fields": ["release"]}]
    assert report["before_sha256"] != report["after_sha256"]
    assert not report["installation_changed"]
    assert not report["authorization_granted"]


def test_review_diff_add_and_remove():
    before = read_local_yaml(REVIEW)
    empty = {"schema_version": 1, "records": []}
    assert ta.diff_reviews(empty, before)["added"] == ["pandoc"]
    assert ta.diff_reviews(before, empty)["removed"] == ["pandoc"]
    assert ta.diff_reviews(before, before)["unchanged_count"] == 1


def test_invalid_diff_input_rejected():
    with pytest.raises(ValueError):
        ta.diff_reviews(read_local_yaml(REVIEW), {})


def test_sbom_summary_and_cli(capsys):
    report = ta.review_sbom(BOM)
    assert report["component_records"] == 2
    assert report["declared_edges"] == 1
    assert report["explicit_empty_dependency_lists"] == 1
    assert report["unresolved_reference_count"] == 0
    assert not report["full_schema_validated"]
    assert not report["inventory_complete_verified"]
    assert not report["vulnerability_assessment_performed"]
    assert main(["tools-sbom-review", str(BOM)]) == 0
    assert json.loads(capsys.readouterr().out) == report


def test_missing_dependency_record_is_not_empty(tmp_path):
    data = json.loads(BOM.read_text())
    data["dependencies"] = [{"ref": "synthetic-root", "dependsOn": ["unknown-ref"]}]
    path = tmp_path / "bom.json"
    path.write_text(json.dumps(data))
    report = ta.review_sbom(path)
    assert report["unresolved_reference_count"] == 1
    assert report["component_refs_without_dependency_record"] == 1
    assert report["explicit_empty_dependency_lists"] == 0


@pytest.mark.parametrize("modify", [
    lambda d: d.update(specVersion="2.0"),
    lambda d: d.update(services=[]),
    lambda d: d["components"][0].update(components=[]),
    lambda d: d["components"][0].update({"bom-ref": "synthetic-root"}),
    lambda d: d["dependencies"][0].update(dependsOn=["x", "x"]),
    lambda d: d["dependencies"][0].update(provides=["x"]),
    lambda d: d["dependencies"][0].update(dependsOn=None),
    lambda d: d["components"][0].update(version=None),
])
def test_unsupported_or_malformed_bom(tmp_path, modify):
    data = json.loads(BOM.read_text())
    modify(data)
    path = tmp_path / "bom.json"
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        ta.review_sbom(path)


def test_duplicate_json_and_size_limit(tmp_path, monkeypatch):
    path = tmp_path / "bom.json"
    path.write_text('{"bomFormat":"CycloneDX","bomFormat":"CycloneDX"}')
    with pytest.raises(ValueError, match="duplicate"):
        ta.review_sbom(path)
    monkeypatch.setattr(ta, "MAX_BOM_BYTES", 8)
    with pytest.raises(ValueError, match="exceeds"):
        ta.review_sbom(path)
