import json
import sys

from helpers import run_cli
from zero_scout.manifest import ROOT
from zero_scout.tool_actions import apply, recipe_digest
from zero_scout.tool_hosts import check_hosts
from zero_scout.tool_mcp import MCPClient, guarded_call, load_config
from zero_scout.tool_permissions import grant

BURP = ROOT / "resources/local-fixtures/burp-mcp-example.yaml"
HOSTS = ROOT / "resources/local-fixtures/host-discovery-example.yaml"


def grant_action(db, tool_id, action, scope="engagement:one", row=None):
    record = {"tool_id": tool_id, "action": action, "scope_ref": scope,
              "granted_by": "owner", "granted_at": "2026-12-10T00:00:00Z"}
    if row is not None:
        record["recipe_digest"] = recipe_digest(row, scope)
    grant(db, record)


def plan(action="install", tool_id="nmap", extra=None):
    row = {"tool_id": tool_id, "action": action,
           "commands": [[sys.executable, "-c", "print('tool-ok')"]],
           "rollback_commands": [[sys.executable, "-c", "print('rollback-ok')"]]}
    if extra:
        row.update(extra)
    return {"schema_version": 1, "authorization_ref": "engagement:one", "actions": [row]}


def test_apply_defaults_to_plan_only(tmp_path):
    result = apply(plan(), db=tmp_path / "p.sqlite3")
    assert result["execution"] is False
    assert all(row["executed"] is False for row in result["results"])


def test_apply_requires_permission_and_records_update_state(tmp_path):
    db, state = tmp_path / "p.sqlite3", tmp_path / "state.json"
    try:
        apply(plan(), db=db, execute=True, state=state)
        raise AssertionError("execution without permission was accepted")
    except ValueError as exc:
        assert "permission denied" in str(exc)

    update = plan("update", extra={"from_version": "1", "to_version": "2"})
    grant_action(db, "nmap", "update", row=update["actions"][0])
    result = apply(update,
                   db=db, execute=True, state=state)
    assert result["results"][0]["executed"] is True
    assert json.loads(state.read_text())["tools"]["nmap"]["from_version"] == "1"

    grant_action(db, "nmap", "rollback", row=plan("rollback")["actions"][0])
    rolled = apply(plan("rollback"), db=db, execute=True, state=state)
    assert rolled["results"][0]["executed"] is True
    assert "nmap" not in json.loads(state.read_text())["tools"]


def test_burp_mcp_lists_and_calls_under_permission(tmp_path):
    config = load_config(BURP)
    with MCPClient(config) as client:
        assert any(tool["name"] == "proxy.http_history" for tool in client.tools())
    db = tmp_path / "p.sqlite3"
    try:
        guarded_call(config, db=db, scope="engagement:one", name="proxy.http_history", arguments={})
        raise AssertionError("mcp call without permission was accepted")
    except ValueError as exc:
        assert "permission denied" in str(exc)
    grant_action(db, "burpsuite", "mcp-call")
    result = guarded_call(config, db=db, scope="engagement:one",
                          name="proxy.http_history", arguments={})
    assert result["result"]["content"][0]["text"] == "mcp-ok"
    assert result["host_config_changed"] is False


def test_host_discovery_check_is_gated(tmp_path):
    config = {"schema_version": 1, "hosts": [
        {"id": "opencode", "command": [sys.executable, "-c", "print('zero-scout (primary)')"],
         "expected": "zero-scout (primary)"}]}
    db = tmp_path / "p.sqlite3"
    denied = check_hosts(config, db=db, scope="engagement:one")
    assert denied["results"][0]["status"] == "permission-denied"
    grant_action(db, "opencode", "host-check")
    result = check_hosts(config, db=db, scope="engagement:one")
    assert result["results"][0]["discovered"] is True
    assert result["model_reasoning_verified"] is False


def test_cli_apply_and_burp(tmp_path):
    source = tmp_path / "plan.yaml"
    source.write_text(json.dumps(plan()), encoding="utf-8")
    result = run_cli("tools-apply", str(source))
    assert result.returncode == 0, result.stderr
    assert '"execution": false' in result.stdout

    result = run_cli("tools-burp", str(BURP), "--scope", "engagement:one", "--list")
    assert result.returncode != 0
    assert "permission denied" in result.stderr
