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
