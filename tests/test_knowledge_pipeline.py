import json

import pytest

from helpers import run_cli
from zero_scout.advisory import refresh
from zero_scout.benchmark import protocol
from zero_scout.burp_native import connect
from zero_scout.manifest import ROOT
from zero_scout.reports import harvest, ingest
from zero_scout.tool_permissions import grant
from zero_scout.tool_actions import recipe_digest

CASES = ROOT / "resources/local-fixtures/evaluation-cases.json"
ANSWERS = ROOT / "resources/local-fixtures/evaluation-answers.json"
PREDICTIONS = ROOT / "resources/local-fixtures/evaluation-predictions.json"
BURP = ROOT / "resources/local-fixtures/burp-mcp-example.yaml"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_advisory_refresh_normalizes_owner_records():
    data = {"schema_version": 1, "advisories": [
        {"id": "CVE-2026-0001", "cwe": "CWE-79", "component": "web",
         "affected": "<2.0", "fixed": "2.0", "source_ref": "owner-feed"}]}
    result = refresh(data)
    assert result["count"] == 1
    assert result["network_access"] is False
    assert result["advisories"][0]["digest"]

    data["advisories"].append(dict(data["advisories"][0]))
    with pytest.raises(ValueError, match="duplicate"):
        refresh(data)


def test_disclosed_corpus_ingestion():
    data = {"schema_version": 1, "reports": [
        {"id": "R1", "policy": "Ownership enforced", "observation": "Two owned accounts compared",
         "disposition": "actual-vulnerability", "source_ref": "owner-report-001"}]}
    result = ingest(data)
    assert result["count"] == 1
    assert result["cases"][0]["provenance"] == "disclosed"
    assert result["network_access"] is False

    data["reports"][0]["disposition"] = "confirmed"
    with pytest.raises(ValueError, match="invalid disposition"):
        ingest(data)


def test_harvest_plan_is_permission_gated(tmp_path):
    plan = {"schema_version": 1, "authorization_ref": "engagement:one", "actions": [
        {"tool_id": "harvester", "action": "harvest",
         "commands": [["python3", "-c", "print('harvest-ok')"]]}]}
    assert harvest(plan)["execution"] is False
    with pytest.raises(ValueError, match="permission denied"):
        harvest(plan, db=tmp_path / "p.sqlite3", execute=True)
    grant(tmp_path / "p.sqlite3", {"tool_id": "harvester", "action": "harvest",
                                   "scope_ref": "engagement:one", "granted_by": "owner",
                                   "granted_at": "2026-12-10T00:00:00Z",
                                   "recipe_digest": recipe_digest(plan["actions"][0], "engagement:one")})
    assert harvest(plan, db=tmp_path / "p.sqlite3", execute=True)["execution"] is True


def test_benchmark_protocol_checks_supplied_artifacts():
    result = protocol(load(CASES), load(ANSWERS), load(PREDICTIONS), holdout=0.25)
    assert result["model_invoked"] is False
    assert result["independent_runner_verified"] is False
    assert result["holdout_count"] >= 1
    assert result["case_sha256"] != result["answer_sha256"]


def test_burp_native_inspects_and_lists_with_permission(tmp_path):
    result = connect(BURP, scope="engagement:one")
    assert result["metadata"]["burp_declared"] is True
    assert result["connection_attempted"] is False
    assert "response" not in result
    with pytest.raises(ValueError, match="permission denied"):
        connect(BURP, scope="engagement:one", permission_db=tmp_path / "p.sqlite3",
                call="proxy.http_history")
    grant(tmp_path / "p.sqlite3", {"tool_id": "burpsuite", "action": "mcp-call",
                                   "scope_ref": "engagement:one", "granted_by": "owner",
                                   "granted_at": "2026-12-10T00:00:00Z"})
    listed = connect(BURP, scope="engagement:one", permission_db=tmp_path / "p.sqlite3")
    assert "proxy.http_history" in listed["response"]["tools"]
    result = connect(BURP, scope="engagement:one", permission_db=tmp_path / "p.sqlite3",
                     call="proxy.http_history", arguments={})
    assert result["response"]["call"]["content"][0]["text"] == "mcp-ok"


def test_cli_pipeline_commands(tmp_path):
    for command, path in (("advisory-refresh", None), ("reports-corpus", None),
                          ("benchmark-protocol", None)):
        if command == "advisory-refresh":
            source = str(tmp_path / "zs-adv.json")
            with open(source, "w", encoding="utf-8") as handle:
                json.dump({"schema_version": 1, "advisories": [
                    {"id": "CVE-X", "cwe": "CWE-79", "component": "web",
                     "affected": "1", "fixed": "2", "source_ref": "owner"}]}, handle)
            result = run_cli(command, source)
        elif command == "reports-corpus":
            source = str(tmp_path / "zs-reports.json")
            with open(source, "w", encoding="utf-8") as handle:
                json.dump({"schema_version": 1, "reports": [
                    {"id": "R1", "policy": "p", "observation": "o",
                     "disposition": "expected-behavior", "source_ref": "s"}]}, handle)
            result = run_cli(command, source)
        else:
            result = run_cli(command, str(CASES), str(ANSWERS), str(PREDICTIONS))
        assert result.returncode == 0, result.stderr
