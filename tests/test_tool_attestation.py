import json

import pytest

from helpers import run_cli
from zero_scout.manifest import ROOT
from zero_scout.tool_audit import append_review, attest_audit, verify_audit

REVIEW = ROOT / "resources/local-fixtures/tool-review-example.yaml"


def review():
    import yaml

    return yaml.safe_load(REVIEW.read_text(encoding="utf-8"))


def seeded_db(tmp_path):
    db = tmp_path / "review.sqlite3"
    append_review(db, review(), expected_revision=0)
    return db


def test_owner_attestation_verifies_head(tmp_path):
    db = seeded_db(tmp_path)
    result = attest_audit(db, key="owner-secret-key-1234567890")
    assert result["status"] == "owner-attestation-written"
    assert result["key_stored"] is False
    assert result["immutable"] is False

    verified = verify_audit(db, attestation_path=tmp_path / "review.attestation.json",
                            key="owner-secret-key-1234567890")
    assert verified["author_authenticated"] is False
    assert verified["shared_key_verified"] is True
    assert verified["attestation_verified"] is True
    assert verify_audit(db)["author_authenticated"] is False


def test_wrong_key_and_tampered_attestation_fail(tmp_path):
    db = seeded_db(tmp_path)
    attestation = tmp_path / "review.attestation.json"
    attest_audit(db, key="owner-secret-key-1234567890", attestation_path=attestation)
    with pytest.raises(ValueError, match="signature mismatch"):
        verify_audit(db, attestation_path=attestation, key="wrong-secret-key-123456")

    payload = json.loads(attestation.read_text(encoding="utf-8"))
    payload["head_sha256"] = "0" * 64
    attestation.write_text(json.dumps(payload), encoding="utf-8")
    with pytest.raises(ValueError, match="does not describe"):
        verify_audit(db, attestation_path=attestation, key="owner-secret-key-1234567890")


def test_attestation_requires_matching_key_and_path(tmp_path):
    db = seeded_db(tmp_path)
    with pytest.raises(ValueError, match="supplied together"):
        verify_audit(db, attestation_path=tmp_path / "missing.json")
    with pytest.raises(ValueError, match="at least 16 bytes"):
        attest_audit(db, key="short")


def test_cli_attestation_round_trip(tmp_path):
    db = seeded_db(tmp_path)
    key = tmp_path / "owner.key"
    key.write_text("owner-secret-key-1234567890", encoding="utf-8")
    attestation = tmp_path / "head.json"
    save = run_cli("tools-audit-attest", str(db), "--hmac-key-file", str(key),
                   "--attestation", str(attestation))
    assert save.returncode == 0, save.stderr
    check = run_cli("tools-audit-verify", str(db), "--attestation", str(attestation),
                    "--hmac-key-file", str(key))
    assert check.returncode == 0, check.stderr
    assert '"shared_key_verified": true' in check.stdout
    assert '"author_authenticated": false' in check.stdout
