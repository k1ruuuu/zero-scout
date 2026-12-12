from copy import deepcopy
from datetime import datetime, timezone
from hashlib import sha256
import json
import sqlite3

import pytest
import yaml

from helpers import run_cli
from test_enumeration import VALID_SURFACE_MAP
from test_recon import VALID_INVENTORY
from test_vuln_research import VALID_CANDIDATES
from zero_scout.manifest import load_manifest
from zero_scout.phase_metadata import audit_metadata
from zero_scout.review import review_bundle
from zero_scout.scope import evaluate_scope
from zero_scout.state import read_checkpoint, save_checkpoint
from zero_scout.surfaces import validate_surface_map
from zero_scout.validate import load_yaml_file


@pytest.fixture
def bundle(tmp_path):
    content = b"Synthetic control record: scanner classification was incorrect.\n"
    (tmp_path / "control.txt").write_bytes(content)
    documents = deepcopy({"assets": VALID_INVENTORY, "surfaces": VALID_SURFACE_MAP, "candidates": VALID_CANDIDATES})
    documents["surfaces"]["surfaces"][0].update(value="/health", source="documentation", auth_required=False)
    documents["candidates"]["candidates"][0].update(
        hypothesis="Scanner misclassified the health status", observed_evidence="Synthetic scanner verdict",
        next_action="Compare with online fixture", status="observed",
    )
    return {
        "schema_version": 1, "documents": documents,
        "evidence": [{"id": "E1", "kind": "control", "timestamp": "2026-12-06T07:30:00+07:00",
                      "path": "control.txt", "sha256": sha256(content).hexdigest()}],
        "reviews": [{"id": "R1", "candidate_ref": "C001", "disposition": "scanner-false-positive",
                     "evidence_ids": ["E1"], "reason": "The response matched the intended health contract."}],
    }


def test_review_normalizes_time_and_retains_control(bundle, tmp_path):
    result, artifacts = review_bundle(bundle, tmp_path)
    evidence = result["evidence"][0]
    assert evidence["timestamp"] == "2026-12-06T00:30:00Z"
    assert artifacts[evidence["sha256"]] == (tmp_path / "control.txt").read_bytes()
    assert result["reviews"][0]["disposition"] == "scanner-false-positive"


@pytest.mark.parametrize("field, destination", [("surface_id", "candidates"), ("asset_id", "surfaces")])
def test_review_rejects_dangling_record_references(bundle, tmp_path, field, destination):
    bundle["documents"][destination][destination][0][field] = "missing"
    with pytest.raises(ValueError, match="unknown ID"):
        review_bundle(bundle, tmp_path)


def test_confidence_does_not_replace_control_evidence(bundle, tmp_path):
    bundle["evidence"][0].update(kind="source", commit="a" * 40)
    with pytest.raises(ValueError, match="requires control evidence"):
        review_bundle(bundle, tmp_path)


def test_review_rejects_mismatched_authorization_references(bundle, tmp_path):
    bundle["documents"]["candidates"]["authorization_ref"] = "another-record"
    with pytest.raises(ValueError, match="same authorization_ref"):
        review_bundle(bundle, tmp_path)


def test_review_rejects_changed_bytes_and_unbound_response(bundle, tmp_path):
    original = deepcopy(bundle["evidence"][0])
    bundle["evidence"][0].update(kind="response", request_ref="missing")
    with pytest.raises(ValueError, match="unknown ID"):
        review_bundle(bundle, tmp_path)
    bundle["evidence"][0] = original
    (tmp_path / "control.txt").write_text("changed", encoding="utf-8")
    with pytest.raises(ValueError, match="digest mismatch"):
        review_bundle(bundle, tmp_path)


def test_review_rejects_artifact_outside_bundle(bundle, tmp_path):
    bundle["evidence"][0]["path"] = "../control.txt"
    with pytest.raises(ValueError, match="inside the bundle"):
        review_bundle(bundle, tmp_path)


@pytest.mark.parametrize("mutation, expected", [
    ({"surfaces": {}}, "must be a list"),
    ({"generated_at": "2026-12-06"}, "timestamp with a timezone"),
    ({"metadata": {"nested": [{"Api-Key": "not for logs"}]}}, "forbidden field"),
])
def test_bad_types_and_nested_fields_fail_validation(mutation, expected):
    failures = validate_surface_map({**VALID_SURFACE_MAP, **mutation})
    assert any(expected in failure for failure in failures)
    assert all("not for logs" not in failure for failure in failures)


def test_cli_rejects_duplicate_keys_and_malformed_yaml(tmp_path):
    source = tmp_path / "scope.yaml"
    source.write_text("authorization_ref: first\nauthorization_ref: second\n", encoding="utf-8")
    out = run_cli("scope-check", str(source))
    assert out.returncode == 1 and "unique strings" in out.stderr and "Traceback" not in out.stderr
    source.write_text("invalid: [\n", encoding="utf-8")
    out = run_cli("scope-check", str(source))
    assert out.returncode == 1 and "invalid YAML at line" in out.stderr and "Traceback" not in out.stderr


def test_scope_exclusions_expiration_and_transitive_ownership():
    authorization = "scope:example"
    assets = [{"host": domain, "authorization_ref": authorization, "ownership": "confirmed", "ownership_ref": "owner:1"}
              for domain in ("example.test", "public.example.test", "alias.example.test", "loop.example.test",
                             "staging.example.test", "child.staging.example.test", "expired.example.test", "wrong.example.test")]
    assets[-2]["expires_at"] = "2026-12-05T00:00:00-05:00"
    assets[-1]["authorization_ref"] = "scope:wrong"
    policy = {"schema_version": 1, "authorization_ref": authorization, "expires_at": "2026-12-07T00:00:00Z",
              "include": ["*.example.test"], "exclude": ["staging.example.test"], "assets": assets,
              "observed_links": [{"kind": "cname", "source": "alias.example.test", "destination": "wrong.example.test", "evidence_ref": "observed:1"},
                                 {"kind": "redirect", "source": "loop.example.test", "destination": "loop.example.test", "evidence_ref": "observed:2"}]}
    decisions = evaluate_scope(policy, at=datetime(2026, 12, 6, tzinfo=timezone.utc))
    assert decisions == {
        "example.test": "not-included", "public.example.test": "recorded-in-scope",
        "alias.example.test": "unverified-destination", "loop.example.test": "unverified-destination",
        "staging.example.test": "excluded", "child.staging.example.test": "excluded",
        "expired.example.test": "expired", "wrong.example.test": "unverified",
    }
    assert set(evaluate_scope(policy, at=datetime(2026, 12, 7, tzinfo=timezone.utc)).values()) == {"expired"}


def state_input(bundle):
    return {"state_version": 1, "engagement_id": "review-test", "progress": {"status": "in-review", "pending": ["Review control"]},
            "bundle": bundle}


def test_state_cli_resumes_history_and_copies_without_original(bundle, tmp_path):
    db = tmp_path / "review #1.sqlite3"
    source = tmp_path / "checkpoint.yaml"
    source.write_text(yaml.safe_dump(state_input(bundle)), encoding="utf-8")
    result = run_cli("state-save", str(db), str(source), "--expected-revision", "0")
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["revision"] == 1
    assert db.stat().st_mode & 0o777 == 0o600
    original = (tmp_path / "control.txt").read_bytes()
    (tmp_path / "control.txt").unlink()
    resumed = run_cli("state-resume", str(db))
    assert resumed.returncode == 0, resumed.stderr
    assert json.loads(resumed.stdout)["revision"] == 1
    editable = run_cli("state-resume", str(db), "--revision", "1", "--checkpoint-input")
    assert editable.returncode == 0, editable.stderr
    saved = json.loads(editable.stdout)
    new_ready = {"status": "ready-for-human-review", "pending": []}
    source.write_text(json.dumps({**saved, "progress": new_ready}), encoding="utf-8")
    result = run_cli("state-save", str(db), str(source), "--expected-revision", "1")
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["revision"] == 2
    stale = run_cli("state-save", str(db), str(source), "--expected-revision", "1")
    assert stale.returncode == 1 and "stale checkpoint" in stale.stderr
    assert read_checkpoint(db, 1, evidence_id="E1") == original
    assert read_checkpoint(db, 1)["progress"]["pending"] == ["Review control"]
    assert read_checkpoint(db)["progress"] == new_ready
    with sqlite3.connect(db) as connection:
        assert connection.execute("SELECT count(*) FROM blobs").fetchone()[0] == 1


def test_checkpoint_conflicts_and_corruption_fail_closed(bundle, tmp_path):
    db = tmp_path / "review.sqlite3"
    payload = state_input(bundle)
    save_checkpoint(db, payload, tmp_path, expected_revision=0)
    with pytest.raises(ValueError, match="stale checkpoint"):
        save_checkpoint(db, payload, tmp_path, expected_revision=0)
    with pytest.raises(ValueError, match="different engagement"):
        save_checkpoint(db, {**payload, "engagement_id": "other"}, tmp_path, expected_revision=1)
    assert read_checkpoint(db)["revision"] == 1
    with sqlite3.connect(db) as connection:
        connection.execute("UPDATE blobs SET content = ?", (b"corrupted",))
    with pytest.raises(ValueError, match="evidence integrity mismatch"):
        read_checkpoint(db)
    with pytest.raises(ValueError, match="evidence integrity mismatch"):
        save_checkpoint(db, payload, tmp_path, expected_revision=1)


def test_state_rejects_non_checkpoint_database(tmp_path):
    db = tmp_path / "unknown.db"
    with sqlite3.connect(db) as connection:
        connection.execute("PRAGMA user_version = 1")
    with pytest.raises(ValueError, match="unsupported checkpoint database"):
        read_checkpoint(db)


def test_phase_metadata_audit_rejects_cycles_unknown_hints_and_missing_rule():
    manifest = load_manifest()
    graph = load_yaml_file("workflows/phase-graph.yaml")
    workflows = {row["id"]: load_yaml_file(row["path"]) for row in manifest["workflows"] if row["id"] != "zs.graph.phases"}
    assert audit_metadata(manifest, graph, workflows) == []
    graph["phases"][0]["depends_on"] = ["P02"]
    workflows["zs.workflow.recon"]["steps"][0]["next"] = "P99"
    workflows["zs.workflow.recon"]["rules"].remove("zs.rules.authorization")
    failures = audit_metadata(manifest, graph, workflows)
    assert any("cyclic phase dependencies" in error for error in failures)
    assert any("next: unknown reference" in error for error in failures)
    assert any("missing authorization rule" in error for error in failures)


def test_reviewed_finding_needs_its_own_validation_evidence(bundle, tmp_path):
    from zero_scout.validations import GATE_FIELDS

    documents = bundle['documents']
    documents['findings'] = {
        'id': 'F1', 'title': 'Synthetic health review', 'target': 'example.test', 'phase': 'P06',
        'class': 'Configuration', 'severity': 'low', 'cvss': 'N/A', 'status': 'confirmed',
        'confidence': 'confirmed', 'summary': 'The synthetic health summary contained a fixture-only marker.',
        'impact': 'The marker is visible in the saved synthetic record.', 'reproduction': 'Review the saved fixture.',
        'evidence': ['E1'], 'remediation': 'Keep fixture markers out of status summaries.',
    }
    proof = {'id': 'V1', 'candidate_ref': 'C001', 'poc_ref': 'fixture', 'status': 'passed',
             'finding_ref': 'F1', 'impact_statement': 'Fixture marker present', 'boundary': 'fixture',
             'next_action': 'Human review', **dict.fromkeys(GATE_FIELDS, True)}
    documents['validations'] = {'generated_at': '2026-12-06T00:30:00Z',
                                'authorization_ref': 'program-page:example', 'validations': [proof]}
    for identifier, kind, extra in (('E2', 'source', {'commit': 'a' * 40}),
                                    ('E3', 'validation', {'validation_ref': 'V1'})):
        body = f'{kind} fixture'.encode()
        (tmp_path / identifier).write_bytes(body)
        bundle['evidence'].append({'id': identifier, 'kind': kind, 'timestamp': '2026-12-06T00:30:00Z',
                                   'path': identifier, 'sha256': sha256(body).hexdigest(), **extra})
    bundle['reviews'][0].update(disposition='actual-vulnerability', finding_ref='F1', validation_ref='V1',
                                evidence_ids=['E1', 'E2', 'E3'], component='health', endpoint='/health', root_cause='fixture marker')
    normalized, _ = review_bundle(bundle, tmp_path)
    assert len(normalized['reviews'][0]['root_fingerprint']) == 64
    assert normalized['reviews'][0]['root_fingerprint'] != normalized['reviews'][0]['evidence_fingerprint']
    proof['gate_scope'] = False
    with pytest.raises(ValueError, match='all seven gate answers true'):
        review_bundle(bundle, tmp_path)
    proof['gate_scope'] = True
    documents['validations']['validations'].append({**proof, 'id': 'V2'})
    bundle['evidence'][-1]['validation_ref'] = 'V2'
    with pytest.raises(ValueError, match='matching passed validation'):
        review_bundle(bundle, tmp_path)
    bundle['evidence'][-1]['validation_ref'] = 'V1'
    proof['candidate_ref'] = 'never-created'
    with pytest.raises(ValueError, match='unknown ID'):
        review_bundle(bundle, tmp_path)


def test_report_render_matches_checked_in_markdown(tmp_path):
    from zero_scout.manifest import ROOT

    document = {
        'id': 'F1', 'title': 'Synthetic configuration review', 'target': 'example.test',
        'phase': 'P10', 'class': 'Configuration', 'severity': 'informational', 'cvss': 'N/A',
        'status': 'candidate', 'confidence': 'speculative', 'summary': 'The fixture labels need review.',
        'impact': 'No impact was observed.', 'reproduction': 'Compare the provided online records.',
        'evidence': ['redacted-fixture.txt'], 'remediation': 'Document the expected labels.',
    }
    source = tmp_path / 'finding.yaml'
    source.write_text(yaml.safe_dump(document), encoding='utf-8')
    result = run_cli('render', str(source))
    assert result.returncode == 0, result.stderr
    assert result.stdout == (ROOT / 'tests/fixtures/online-report.md').read_text(encoding='utf-8')


def test_workflow_local_review_executes_without_external_actions(bundle, tmp_path, monkeypatch):
    from zero_scout import live_dispatch
    monkeypatch.setattr(live_dispatch, "apply_actions", lambda *a, **kw: pytest.fail("external action invoked"))
    scope = bundle["documents"]["candidates"]["authorization_ref"]
    request = {"schema_version": 1, "authorization_ref": scope, "start": "P01", "end": "P10"}
    payload = {"schema_version": 1, "authorization_ref": scope, "local_review": bundle}
    result = live_dispatch.execute(request, payload, run=True, root=tmp_path)
    assert result["execution"] is True and result["status"] == "local-review-completed"
    assert result["phase_gates_verified"] is False
    assert result["authorization_granted"] is False
    assert result["tools_invoked"] == result["targets_contacted"] == []
    assert result["steps"][0]["review_count"] == 1
    req_path, action_path = tmp_path / "request.yaml", tmp_path / "actions.yaml"
    req_path.write_text(yaml.safe_dump(request), encoding="utf-8")
    action_path.write_text(yaml.safe_dump(payload), encoding="utf-8")
    out = run_cli("workflow-run", str(req_path), str(action_path), "--execute")
    assert out.returncode == 0, out.stderr
    assert json.loads(out.stdout)["status"] == "local-review-completed"


def test_workflow_local_review_rejects_bad_scope_and_evidence(bundle, tmp_path):
    from zero_scout.live_dispatch import execute
    scope = bundle["documents"]["candidates"]["authorization_ref"]
    request = {"schema_version": 1, "authorization_ref": scope, "start": "P01", "end": "P10"}
    payload = {"schema_version": 1, "authorization_ref": "wrong", "local_review": bundle}
    with pytest.raises(ValueError, match="scope mismatch"):
        execute(request, payload, run=True, root=tmp_path)
    payload["authorization_ref"] = scope
    (tmp_path / "control.txt").write_text("changed", encoding="utf-8")
    with pytest.raises(ValueError, match="digest mismatch"):
        execute(request, payload, run=True, root=tmp_path)
