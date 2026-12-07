import asyncio
import copy
import json
import os
import sys
from pathlib import Path

import pytest

from zero_scout.cli import main
from zero_scout.evidence import hash_artifact
from zero_scout.local_tools import prepare_report, validate_record
from zero_scout.report_bundle import build_report, export_report
from zero_scout.scoring import score_vector
from zero_scout.state import checkpoint_state, resume_plan, save_engagement_state
from zero_scout.validations import GATE_FIELDS

TIME = "2026-12-07T12:00:00Z"
VECTOR = "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"


@pytest.fixture
def bundle(tmp_path):
    artifact = tmp_path / "review.txt"
    artifact.write_text("Synthetic unit test record: policy check failed.", encoding="utf-8")
    return {
        "title": "Synthetic control review",
        "findings": {"findings": [{
            "id": "F1", "title": "Missing local control", "target": "fixture.test",
            "phase": "P06", "class": "access-control", "severity": "medium",
            "cvss": 5.3, "status": "confirmed", "confidence": "confirmed",
            "summary": "The synthetic policy test returned an unexpected decision.",
            "impact": "A fictional record was visible in the fixture.",
            "reproduction": ["Run the local regression fixture."],
            "evidence": ["E1"], "remediation": "Enforce the expected policy.",
            "candidate_ref": "C1",
        }]},
        "validations": {"generated_at": TIME, "authorization_ref": "AUTH-FIXTURE",
                        "validations": [{
            "id": "V1", "candidate_ref": "C1", "poc_ref": "E1", "status": "passed",
            **{field: True for field in GATE_FIELDS},
            "impact_statement": "Synthetic control test failed.",
            "boundary": "authorization", "next_action": "review", "finding_ref": "F1",
        }]},
        "evidence": {"generated_at": TIME, "evidence": [{
            "id": "E1", "kind": "other", "source": "tester_note", "captured_at": TIME,
            "sha256": hash_artifact(artifact), "redaction_status": "reviewed",
            "artifact_path": "review.txt", "related_refs": ["F1"],
        }]},
    }


def test_local_review_pipeline(bundle, tmp_path):
    report = build_report(bundle, bundle_root=tmp_path)
    assert report["status"] == "review_draft"
    assert report["total"] == 1
    assert report["severity_counts"]["medium"] == 1
    assert report["findings"][0]["evidence"][0]["id"] == "E1"
    assert report["findings"][0]["validation_ref"] == "V1"
    assert "artifact_path" not in report["findings"][0]["evidence"][0]
    assert "Synthetic unit test record" not in json.dumps(report)


@pytest.mark.parametrize("fmt", ["md", "json", "html", "pdf", "docx"])
def test_report_exports(bundle, tmp_path, fmt):
    if fmt == "pdf":
        pytest.importorskip("reportlab")
    if fmt == "docx":
        pytest.importorskip("docx")
    report = build_report(bundle, bundle_root=tmp_path)
    path = tmp_path / ("report." + fmt)
    export_report(report, path, fmt)
    data = path.read_bytes()
    assert data
    if fmt == "pdf":
        assert data.startswith(b"%PDF")
    elif fmt == "docx":
        assert data.startswith(b"PK")
    elif fmt == "json":
        assert json.loads(data)["total"] == 1
    else:
        assert b"REVIEW DRAFT" in data
    with pytest.raises(FileExistsError):
        export_report(report, path, fmt)


def test_report_rejects_unreviewed_and_unvalidated_records(bundle, tmp_path):
    bad = copy.deepcopy(bundle)
    bad["evidence"]["evidence"][0]["redaction_status"] = "pending"
    with pytest.raises(ValueError, match="redaction review"):
        build_report(bad)
    bad = copy.deepcopy(bundle)
    bad["validations"]["validations"][0]["status"] = "pending"
    with pytest.raises(ValueError, match="passed validation"):
        build_report(bad)
    bad = copy.deepcopy(bundle)
    bad["findings"]["findings"][0]["evidence"] = ["MISSING"]
    with pytest.raises(ValueError, match="evidence IDs"):
        build_report(bad)
    (tmp_path / "review.txt").write_text("changed", encoding="utf-8")
    with pytest.raises(ValueError, match="sha256"):
        build_report(bundle, bundle_root=tmp_path)


def test_html_does_not_execute_supplied_markup(bundle, tmp_path):
    bundle["findings"]["findings"][0]["title"] = "<script>example</script>"
    path = tmp_path / "report.html"
    export_report(build_report(bundle), path, "html")
    text = path.read_text()
    assert "<script>" not in text
    assert "&lt;script&gt;" in text


def test_cli_report_export(bundle, tmp_path):
    path = tmp_path / "bundle.json"
    path.write_text(json.dumps(bundle), encoding="utf-8")
    output = tmp_path / "output.json"
    assert main(["report-export", str(path), "--format", "json", "--output", str(output),
                 "--bundle-root", str(tmp_path)]) == 0
    assert json.loads(output.read_text())["total"] == 1


def test_cvss_scores():
    pytest.importorskip("cvss")
    assert score_vector(VECTOR)["score"] == 9.8
    v4 = "CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N"
    assert 0 <= score_vector(v4)["score"] <= 10
    with pytest.raises(ValueError):
        score_vector("CVSS:3.1/AV:N")


def test_local_adapters_never_accept_dynamic_tool_names(bundle):
    assert prepare_report(bundle)["ok"]
    assert validate_record("finding", bundle["findings"])["valid"]
    with pytest.raises(ValueError):
        validate_record("shell", {})


def test_mcp_stdio_protocol():
    pytest.importorskip("mcp")
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    root = Path(__file__).resolve().parents[1]
    async def run():
        server = StdioServerParameters(command=sys.executable,
            args=["-m", "zero_scout.mcp_server"],
            env={**os.environ, "PYTHONPATH": str(root / "scripts")})
        async with stdio_client(server) as (reader, writer):
            async with ClientSession(reader, writer) as session:
                await session.initialize()
                listed = await session.list_tools()
                assert {tool.name for tool in listed.tools} == {
                    "validate_local_record", "cvss_score", "prepare_review_report"}
                result = await session.call_tool("cvss_score", {"vector": VECTOR})
                assert not result.isError
                assert "9.8" in str(result.content)
    asyncio.run(asyncio.wait_for(run(), timeout=30))


def test_host_doctor_never_claims_runtime_verified(monkeypatch):
    from zero_scout.host_doctor import inspect_hosts
    monkeypatch.setattr("zero_scout.host_doctor.shutil.which", lambda name: "/fake/" + name)
    report = inspect_hosts()
    assert len(report["hosts"]) == 4
    assert all(host["cli_on_path"] and host["skill_present"] for host in report["hosts"])
    assert all(host["runtime_verified"] is False for host in report["hosts"])
    assert report["runtime_verified"] is False


def test_offline_scope_checkpoint_to_report(bundle, tmp_path):
    from datetime import datetime, timezone
    from zero_scout.scopes import evaluate_scope
    from zero_scout.state import load_engagement_state
    snapshot = {"expires_at": "2026-12-08T10:00:00Z", "entries": [{
        "id": "SCOPE-FIXTURE", "pattern": "fixture.test", "asset_type": "domain",
        "disposition": "include", "authorization_ref": "AUTH-FIXTURE",
        "allowed_techniques": ["passive"],
    }]}
    decision = evaluate_scope(snapshot, "fixture.test", target_type="hostname",
                              technique="passive", now=datetime(2026, 12, 7, tzinfo=timezone.utc))
    assert decision["scope_status"] == "in-scope"
    denied = evaluate_scope(snapshot, "outside.test", target_type="hostname",
                            technique="active_read_only", now=datetime(2026, 12, 7, tzinfo=timezone.utc))
    assert denied["technique_authorized"] is False
    state = {"engagement_id": "ENG-FIXTURE", "program": "Local synthetic review",
             "authorization_ref": "AUTH-FIXTURE", "scope_snapshot_ref": "SCOPE-FIXTURE",
             "created_at": TIME, "updated_at": TIME, "current_phase": "P02",
             "phase_status": {"P01": "completed", "P02": "in_progress"},
             "step_status": {}, "evidence_refs": [], "finding_refs": []}
    saved = checkpoint_state(state, phase="P02", step="R01", result="completed",
                             timestamp=TIME, evidence_refs=["E1"])
    state_file = tmp_path / "engagement.yaml"
    save_engagement_state(state_file, saved)
    reloaded = load_engagement_state(state_file)
    assert resume_plan(reloaded)["next_step"] == "R02"
    assert reloaded["evidence_refs"] == ["E1"]
    report = build_report(bundle, bundle_root=tmp_path)
    assert report["findings"][0]["evidence"][0]["id"] in reloaded["evidence_refs"]


def test_report_golden_summary(bundle):
    from zero_scout.report_bundle import report_text
    expected = """Synthetic control review

REVIEW DRAFT
Recorded validation and evidence metadata only; human review required. Raw artifacts are not embedded.

Executive summary
Recorded findings: 1
Critical: 0
High: 0
Medium: 1
Low: 0
Informational: 0
"""
    assert report_text(build_report(bundle)).startswith(expected)


def test_report_cvss_validation(bundle):
    from zero_scout.report_bundle import build_report
    assert build_report(bundle)["findings"][0]["cvss_assessment"]["verification"] == "supplied_score_only"
    bundle["findings"]["findings"][0]["cvss"] = 11
    with pytest.raises(ValueError, match="CVSS"):
        build_report(bundle)
    pytest.importorskip("cvss")
    bundle["findings"]["findings"][0]["cvss"] = VECTOR
    assessment = build_report(bundle)["findings"][0]["cvss_assessment"]
    assert assessment["score"] == 9.8
    assert assessment["verification"] == "calculated_from_supplied_vector"


def test_review_archive_requires_explicit_selection(bundle, tmp_path):
    from zipfile import ZipFile
    from zero_scout.review_archive import export_review_archive
    output = tmp_path / "review.zip"
    with pytest.raises(ValueError, match="explicitly select"):
        export_review_archive(bundle, tmp_path, [], output)
    with pytest.raises(ValueError, match="referenced"):
        export_review_archive(bundle, tmp_path, ["MISSING"], output)
    export_review_archive(bundle, tmp_path, ["E1"], output)
    with ZipFile(output) as archive:
        manifest = json.loads(archive.read("manifest.json"))
        assert manifest["status"] == "review_draft"
        assert manifest["attachments"][0]["id"] == "E1"
        assert set(archive.namelist()) == {"report.json", "report.txt", "manifest.json", "evidence/001.txt"}
        assert archive.read("evidence/001.txt") == (tmp_path / "review.txt").read_bytes()
    with pytest.raises(FileExistsError):
        export_review_archive(bundle, tmp_path, ["E1"], output)


def test_fixed_mcp_client():
    pytest.importorskip("mcp")
    pytest.importorskip("cvss")
    from zero_scout.mcp_client import call_local_review
    with pytest.raises(ValueError, match="unsupported"):
        call_local_review("shell", {})
    result = call_local_review("cvss_score", {"vector": VECTOR})
    assert result["ok"]
    assert "9.8" in json.dumps(result)
