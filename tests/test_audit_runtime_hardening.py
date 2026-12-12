"""Regression tests for local safety and input validation; no external targets."""
import json
import sys

import pytest

from zero_scout import burp_native, evaluation_online
from zero_scout.live_dispatch import execute
from zero_scout.online import _validate_url
from zero_scout.tool_actions import apply, recipe_digest
from zero_scout.tool_mcp import MCPClient
from zero_scout.tool_permissions import grant


def test_transport_rejects_plaintext_credentials_and_userinfo():
    for url in ("http://example.test/input", "https://user:secret@example.test/input"):
        with pytest.raises(ValueError):
            _validate_url(url)
    with pytest.raises(ValueError, match="HTTPS"):
        _validate_url("http://127.0.0.1:1234", credentialed=True)


def test_invalid_corpus_does_not_contact_provider(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail("provider must not be called")
    monkeypatch.setattr(evaluation_online, "post_json", forbidden)
    with pytest.raises(ValueError):
        evaluation_online.run({"cases": []}, {}, endpoint="https://example.test", model="test")


def test_bad_model_response_is_controlled(monkeypatch):
    corpus = {"schema_version": 1, "cases": [{"id": "a", "policy": "p",
              "observation": "o", "provenance": "synthetic"}]}
    monkeypatch.setattr(evaluation_online, "post_json", lambda *a, **kw: {"choices": []})
    with pytest.raises(ValueError, match="choices"):
        evaluation_online.predict(corpus, endpoint="https://example.test", model="test")


def test_burp_no_grant_does_not_launch(monkeypatch, tmp_path):
    path = tmp_path / "config.yaml"
    path.write_text("server_command: [never-run]\n", encoding="utf-8")
    monkeypatch.setattr(burp_native, "MCPClient", lambda *a, **kw: pytest.fail("process launched"))
    assert not burp_native.connect(path, scope="s")["connection_attempted"]
    with pytest.raises(ValueError, match="permission denied"):
        burp_native.connect(path, scope="s", call="fixture")


def test_failed_command_does_not_record_update(tmp_path):
    db, state = tmp_path / "p.sqlite3", tmp_path / "state.json"
    plan = {"schema_version": 1, "authorization_ref": "s", "actions": [
        {"tool_id": "fixture", "action": "update", "commands": [[sys.executable, "-c", "raise SystemExit(3)"]]}]}
    grant(db, {"tool_id": "fixture", "action": "update", "scope_ref": "s",
               "granted_by": "owner", "granted_at": "2020-01-01T00:00:00Z",
               "recipe_digest": recipe_digest(plan["actions"][0], "s")})
    with pytest.raises(ValueError, match="command failed"):
        apply(plan, db=db, execute=True, state=state)
    assert not state.exists()


def test_live_missing_recipe_fails_closed():
    request = {"schema_version": 1, "authorization_ref": "s", "start": "P01", "end": "P02"}
    with pytest.raises(ValueError, match="missing recipe"):
        execute(request, {}, run=True)


def test_unbound_or_modified_recipe_is_denied(tmp_path):
    db = tmp_path / "p.sqlite3"
    row = {"tool_id": "fixture", "action": "install", "commands": [[sys.executable, "-c", "pass"]]}
    plan = {"schema_version": 1, "authorization_ref": "s", "actions": [row]}
    record = {"tool_id": "fixture", "action": "install", "scope_ref": "s",
              "granted_by": "owner", "granted_at": "2020-01-01T00:00:00Z"}
    grant(db, record)
    with pytest.raises(ValueError, match="recipe digest"):
        apply(plan, db=db, execute=True)
    grant(db, {**record, "recipe_digest": recipe_digest(row, "s")})
    row["commands"][0][-1] = "print('changed')"
    with pytest.raises(ValueError, match="recipe digest"):
        apply(plan, db=db, execute=True)


def test_mcp_silent_fixture_times_out():
    config = {"schema_version": 1, "server_command": [sys.executable, "-c", "import time; time.sleep(10)"]}
    with MCPClient(config, timeout=0.1) as client:
        with pytest.raises(ValueError, match="timed out"):
            client.tools()


def test_remote_host_requires_explicit_approval(monkeypatch):
    monkeypatch.delenv("ZS_APPROVED_ONLINE_HOSTS", raising=False)
    with pytest.raises(ValueError, match="not explicitly approved"):
        _validate_url("https://example.test/")
    monkeypatch.setenv("ZS_APPROVED_ONLINE_HOSTS", "example.test")
    assert _validate_url("https://example.test/") == "https://example.test/"


def test_workflow_execution_refuses_unverified_gates(monkeypatch):
    from zero_scout import live_dispatch
    monkeypatch.setattr(live_dispatch, "apply_actions", lambda *a, **kw: pytest.fail("recipe executed"))
    request = {"schema_version": 1, "authorization_ref": "s", "start": "P01", "end": "P02"}
    with pytest.raises(ValueError, match="phase conditions are not runtime-verified"):
        execute(request, {"P02": {"authorization_ref": "s"}}, run=True)
