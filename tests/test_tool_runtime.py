import json

from helpers import run_cli
from zero_scout.tool_deps import resolve
from zero_scout.tool_normalize import normalize
from zero_scout.tool_permissions import allows, grant, list_grants
from zero_scout.tool_select import select


def test_permission_manager_defaults_deny_and_honours_grants(tmp_path):
    db = tmp_path / "permissions.sqlite3"
    record = {"tool_id": "nmap", "action": "select", "scope_ref": "engagement:one",
              "granted_by": "owner", "granted_at": "2026-12-10T00:00:00Z"}
    assert allows(db, "nmap", "select", "engagement:one") is False
    grant(db, record)
    assert allows(db, "nmap", "select", "engagement:one") is True
    assert allows(db, "nmap", "install", "engagement:one") is False
    assert allows(db, "nmap", "select", "engagement:two") is False
    assert len(list_grants(db)) == 1


def test_permission_expiry_is_enforced(tmp_path):
    db = tmp_path / "permissions.sqlite3"
    grant(db, {"tool_id": "nmap", "action": "select", "scope_ref": "engagement:one",
               "granted_by": "owner", "granted_at": "2026-12-10T00:00:00Z",
               "expires_at": "2026-12-11T00:00:00Z"})
    from datetime import datetime, timezone

    assert allows(db, "nmap", "select", "engagement:one", at=datetime(2026, 12, 10, tzinfo=timezone.utc))
    assert not allows(db, "nmap", "select", "engagement:one", at=datetime(2026, 12, 12, tzinfo=timezone.utc))


def test_dependency_resolver_orders_and_detects_cycles():
    data = {"schema_version": 1, "nodes": [
        {"id": "app", "dependencies": ["lib"]},
        {"id": "lib", "dependencies": []},
    ]}
    result = resolve(data)
    assert result["status"] == "resolved"
    assert result["order"].index("lib") < result["order"].index("app")

    data["nodes"][0]["dependencies"] = ["missing"]
    assert resolve(data)["status"] == "unresolved"

    data["nodes"][0]["dependencies"] = ["lib"]
    data["nodes"][1]["dependencies"] = ["app"]
    assert resolve(data)["cycles"]


def test_dynamic_selection_uses_catalog_and_permissions(tmp_path):
    request = {"schema_version": 1, "authorization_ref": "engagement:one",
               "categories": ["network-security"]}
    db = tmp_path / "permissions.sqlite3"
    result = select(request, db=db)
    assert result["selected"] == []
    assert any(item["permission"] == "denied" for item in result["candidates"])
    grant(db, {"tool_id": "nmap", "action": "select", "scope_ref": "engagement:one",
               "granted_by": "owner", "granted_at": "2026-12-10T00:00:00Z"})
    result = select(request, db=db)
    assert "nmap" in result["selected"]
    assert result["execution"] is False


def test_output_normalizer_maps_scanner_fields():
    source = {"findings": [{
        "fid": "X1", "headline": "Header issue", "host": "example.test", "phase": "P04",
        "kind": "Configuration", "rating": "low", "score": "N/A", "state": "candidate",
        "certainty": "strong", "why": "Observed locally", "so_what": "Limited local effect",
        "steps": "Read the supplied record.", "proof": ["redacted.txt"], "fix": "Apply owner policy",
    }]}
    fields = {"id": "fid", "title": "headline", "target": "host", "phase": "phase",
              "class": "kind", "severity": "rating", "cvss": "score", "status": "state",
              "confidence": "certainty", "summary": "why", "impact": "so_what",
              "reproduction": "steps", "evidence": "proof", "remediation": "fix"}
    result = normalize(source, {"schema_version": 1, "fields": fields})
    assert result["count"] == 1
    assert result["findings"][0]["id"] == "X1"
    assert result["authorization_granted"] is False


def test_cli_dependencies_and_selection(tmp_path):
    deps = tmp_path / "deps.yaml"
    deps.write_text(json.dumps({"schema_version": 1, "nodes": [{"id": "app", "dependencies": ["lib"]}, {"id": "lib"}]}), encoding="utf-8")
    result = run_cli("tools-deps", str(deps))
    assert result.returncode == 0, result.stderr
    assert '"status": "resolved"' in result.stdout

    request = tmp_path / "select.yaml"
    request.write_text(json.dumps({"schema_version": 1, "authorization_ref": "scope:one",
                                   "categories": ["reporting"]}), encoding="utf-8")
    result = run_cli("tools-select", str(request))
    assert result.returncode == 0, result.stderr
    assert '"execution": false' in result.stdout
