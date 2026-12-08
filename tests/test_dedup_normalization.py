from helpers import copy_data
from zero_scout.dedup import fingerprints

RECORD = {
    "component": "Export Service",
    "endpoint": "/api/v1/users/{id}/export",
    "root_cause": "Missing  Object  Ownership Check",
    "class": "IDOR / BOLA",
    "evidence_digests": ["a" * 64, "b" * 64],
}


def test_root_fingerprint_ignores_case_and_whitespace_variants():
    original = fingerprints(RECORD)["root_fingerprint"]
    variant = copy_data(RECORD)
    variant.update(
        component="export service",
        root_cause="missing object ownership check",
    )
    assert fingerprints(variant)["root_fingerprint"] == original


def test_evidence_fingerprint_ignores_repeated_digests():
    original = fingerprints(RECORD)["evidence_fingerprint"]
    repeated = copy_data(RECORD)
    repeated["evidence_digests"] = ["b" * 64, "a" * 64, "a" * 64]
    assert fingerprints(repeated)["evidence_fingerprint"] == original


def test_different_evidence_sets_still_differ():
    changed = copy_data(RECORD)
    changed["evidence_digests"] = ["c" * 64]
    assert fingerprints(changed)["evidence_fingerprint"] != fingerprints(RECORD)["evidence_fingerprint"]
