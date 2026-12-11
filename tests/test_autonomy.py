import json

from helpers import run_cli
from test_enumeration import VALID_SURFACE_MAP
from zero_scout.engagement import record, resume
from zero_scout.hunt_engine import generate
from zero_scout.installer import build
from zero_scout.live_dispatch import execute
from zero_scout.tool_permissions import grant

PLAN_REQ = {"schema_version": 1, "authorization_ref": "engagement:one", "start": "P01", "end": "P10"}
ACTION = {"schema_version": 1, "authorization_ref": "engagement:one", "actions": [
    {"tool_id": "opencode", "action": "install",
     "commands": [["python3", "-c", "print('install-ok')"]]}]}


def grant_action(db, tool, action, scope="engagement:one"):
    grant(db, {"tool_id": tool, "action": action, "scope_ref": scope,
               "granted_by": "owner", "granted_at": "2026-12-10T00:00:00Z"})


def test_engagement_memory_resumes_from_last_sequence(tmp_path):
    db = tmp_path / "memory.sqlite3"
    assert resume(db)["last_sequence"] == 0
    for phase in ("P02", "P03"):
        record(db, {"event": "phase", "phase": phase, "ref": phase, "detail": f"entered {phase}"})
    result = resume(db)
    assert result["last_sequence"] == 2
    assert resume(db, after=1)["events"][0]["phase"] == "P03"


def test_multi_host_installer_requires_grant(tmp_path):
    plan = {"schema_version": 1, "authorization_ref": "engagement:one", "hosts": [
        {"id": "opencode", "actions": ACTION["actions"]}]}
    db = tmp_path / "p.sqlite3"
    result = build(plan, db=db)
    assert result["execution"] is False
    assert result["hosts"][0]["actions"][0]["permission"] == "denied"
    grant_action(db, "opencode", "install")
    assert build(plan, db=db)["hosts"][0]["actions"][0]["permission"] == "granted"


def test_offline_hunt_engine_generates_hypotheses():
    result = generate(VALID_SURFACE_MAP)
    assert result["count"] >= 1
    assert result["targets_contacted"] == []
    assert result["candidates"][0]["status"] == "hypothesis"


def test_live_workflow_is_dry_run_without_execute_flag(tmp_path):
    result = execute(PLAN_REQ, {"P10": ACTION}, db=tmp_path / "p.sqlite3")
    assert result["execution"] is False
    assert any(step["status"] == "no-recipe" for step in result["steps"])
    assert result["authorization_granted"] is False


def test_cli_memory_installer_hunt(tmp_path):
    db = tmp_path / "memory.sqlite3"
    event = tmp_path / "event.yaml"
    event.write_text(json.dumps({"event": "phase", "phase": "P02", "ref": "P02", "detail": "entered"}), encoding="utf-8")
    result = run_cli("engagement", str(db), "--record", str(event))
    assert result.returncode == 0, result.stderr

    result = run_cli("hunt-generate", "resources/local-fixtures/surface-map-example.yaml") if False else None
    surface = tmp_path / "surface.yaml"
    surface.write_text(json.dumps(VALID_SURFACE_MAP), encoding="utf-8")
    result = run_cli("hunt-generate", str(surface))
    assert result.returncode == 0, result.stderr
    assert '"authorization_granted": false' in result.stdout
