import io

import pytest
import yaml

from helpers import copy_data, registered_ids, run_cli
from zero_scout.cli import main
from zero_scout.findings import (
    render_finding,
    summarize,
    validate_findings,
)
from zero_scout.manifest import ROOT, load_manifest
from zero_scout.validate import read_text, validate

VALID_FINDING = {
    "id": "F001",
    "title": "IDOR in User Export API allows reading another user's profile",
    "target": "api.example.test",
    "phase": "P06",
    "class": "IDOR / BOLA",
    "severity": "high",
    "cvss": "CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N",
    "status": "confirmed",
    "confidence": "confirmed",
    "summary": "Authorization boundary crossed: owned test account A read owned test account B profile.",
    "impact": "An authenticated user reads profile email and address fields of another account.",
    "reproduction": "1. Authenticate as test_user_a.\n2. Request GET /api/v1/users/B/export.",
    "evidence": ["F001-req-01.txt (Cookie redacted)", "F001-resp-01.json (timestamp 2026-12-05T00:00:00Z)"],
    "remediation": "Enforce object ownership check against the authenticated session user.",
    "cwe": "CWE-639",
}


@pytest.fixture
def finding_file(tmp_path):
    path = tmp_path / "finding.yaml"
    path.write_text(yaml.safe_dump(VALID_FINDING), encoding="utf-8")
    return path


def copy_valid():
    return copy_data(VALID_FINDING)


def test_valid_single_finding_and_list_pass():
    assert validate_findings(VALID_FINDING) == []
    assert validate_findings({"findings": [VALID_FINDING]}) == []
    assert validate() == []


def test_summary_counts_severities():
    result = summarize(VALID_FINDING)
    assert "findings=1" in result
    assert "high=1" in result


def test_speculative_phrase_is_rejected():
    data = copy_valid()
    data["impact"] = "This could potentially allow an attacker to read data."
    errors = validate_findings(data)
    assert any("could potentially" in error for error in errors)


def test_unrendered_placeholder_is_rejected():
    data = copy_valid()
    data["summary"] = "Crosses {{ boundary }} here."
    errors = validate_findings(data)
    assert any("placeholder" in error for error in errors)


def test_confirmed_status_requires_confirmed_confidence():
    data = copy_valid()
    data["confidence"] = "strong"
    errors = validate_findings(data)
    assert any("confidence" in error for error in errors)


def test_invalid_enum_and_forbidden_field_are_rejected():
    data = copy_valid()
    data["severity"] = "extreme"
    data["cookie"] = "session=secret"
    errors = validate_findings(data)
    assert any("severity" in error for error in errors)
    assert any("forbidden" in error for error in errors)


def test_render_finding_produces_clean_markdown():
    rendered = render_finding(VALID_FINDING)
    assert "# Finding: IDOR in User Export API allows reading another user's profile" in rendered
    assert "CWE-639" in rendered
    assert "- F001-req-01.txt (Cookie redacted)" in rendered
    assert "{" not in rendered
    assert rendered == render_finding(VALID_FINDING, style="hackerone")


@pytest.mark.parametrize(("style", "headings"), [
    ("Bugcrowd", ["## Overview", "## Walkthrough", "## Vulnerability Evidence"]),
    ("YesWeHack", ["| Scope |", "## Description", "## Supporting Evidence"]),
])
def test_cli_explicit_report_style(finding_file, style, headings):
    result = run_cli("render", str(finding_file), "--style", style)
    assert result.returncode == 0, result.stderr
    assert all(heading in result.stdout for heading in headings)
    for field in ("title", "target", "summary", "impact", "reproduction", "remediation"):
        assert VALID_FINDING[field] in result.stdout
    assert all(item in result.stdout for item in VALID_FINDING["evidence"])


@pytest.mark.parametrize(("choice", "heading"), [
    ("\n", "# Finding:"),
    ("Bugcrowd\n", "## Walkthrough"),
    ("YesWeHack\n", "## Supporting Evidence"),
])
def test_cli_asks_for_report_style(finding_file, monkeypatch, capsys, choice, heading):
    monkeypatch.setattr("sys.stdin", io.StringIO(choice))
    assert main(["render", str(finding_file), "--ask-style"]) == 0
    output = capsys.readouterr()
    assert heading in output.out
    assert "Report style" in output.err


def test_render_rejects_invalid_finding():
    data = copy_valid()
    data["impact"] = "It could potentially leak data."
    with pytest.raises(ValueError):
        render_finding(data)


def test_phase_ten_is_available_with_entry_points():
    data = load_manifest()
    phase = next(item for item in data["phases"] if item["id"] == "P10")
    assert phase["status"] == "available"
    assert phase["skill"] in registered_ids(data)
    assert phase["workflow"] in registered_ids(data)
    graph = yaml.safe_load(read_text("workflows/phase-graph.yaml"))
    p10 = next(item for item in graph["phases"] if item["id"] == "P10")
    assert p10["built"] is True
    assert (ROOT / p10["entry"]).is_file()
    assert (ROOT / p10["workflow"]).is_file()


def test_reporting_workflow_references_resolve():
    data = load_manifest()
    ids = registered_ids(data)
    workflow = yaml.safe_load(read_text("workflows/reporting.yaml"))
    assert workflow["skill"] in ids
    assert workflow["schema"] in ids
    for identifier in workflow["rules"]:
        assert identifier in ids
    for step in workflow["steps"]:
        for identifier in step.get("rules", []) + step.get("references", []):
            assert identifier in ids
        if "schema" in step:
            assert step["schema"] in ids
    assert [step["id"] for step in workflow["steps"]] == [
        "G01", "G02", "G03", "G04", "G05"
    ]


@pytest.mark.parametrize(
    ("identifier", "marker"),
    [
        ("zs.ref.reporting.style", "Title formula"),
        ("zs.ref.reporting.severity", "Countering common downgrades"),
    ],
)
def test_reporting_references_are_registered(identifier, marker):
    data = load_manifest()
    entry = next(item for item in data["references"] if item["id"] == identifier)
    text = read_text(entry["path"])
    assert "canonical_source: true" in text
    assert marker in text
    assert entry["id"] in registered_ids(data)


def test_report_quality_rule_is_registered():
    data = load_manifest()
    assert "zs.rules.report-quality" in registered_ids(data)
    text = read_text("skills/zero-scout/rules/REPORT-QUALITY.md")
    assert "could potentially" in text
    assert "Forbidden" in text


def test_report_tool_slot_is_contract_only():
    tools = yaml.safe_load(read_text("integrations/tools.yaml"))
    tool = next(item for item in tools["tools"] if item["id"] == "zs.tool.report")
    assert tool["status"] == "contract-only"
    assert (ROOT / tool["contract"]).is_file()
    assert tool["output_schema"] in registered_ids(load_manifest())


def test_cli_findings_and_render(finding_file):
    val_res = run_cli("findings", str(finding_file))
    assert val_res.returncode == 0, val_res.stderr
    assert "high=1" in val_res.stdout

    ren_res = run_cli("render", str(finding_file))
    assert ren_res.returncode == 0, ren_res.stderr
    assert "# Finding: IDOR in User Export API" in ren_res.stdout


def test_cli_rejects_invalid_finding(tmp_path):
    path = tmp_path / "bad.yaml"
    path.write_text("title: incomplete\n", encoding="utf-8")
    result = run_cli("findings", str(path))
    assert result.returncode == 1
    assert "missing field" in result.stderr
