from zero_scout.integrity import validate_engagement_bundle

VALID_BUNDLE = {
    "assets": {"assets": [{"id": "A1"}]},
    "surfaces": {"surfaces": [{"id": "S1", "asset_id": "A1"}]},
    "candidates": {"candidates": [{"id": "C1", "surface_id": "S1", "validation_ref": "V1"}]},
    "source_leads": {"leads": [{"id": "L1", "candidate_ref": "C1", "validation_ref": "V1", "evidence_ref": "E1"}]},
    "validations": {"validations": [{"id": "V1", "candidate_ref": "C1", "finding_ref": "F1"}]},
    "findings": {"id": "F1"},
    "sessions": {"sessions": [{"id": "SS1", "target_ref": "A1", "cleanup_ref": "CL1"}]},
    "cleanups": {"cleanups": [{"id": "CL1", "session_ref": "SS1"}]},
    "submissions": {"submissions": [{"id": "SUB1", "finding_ref": "F1", "evidence_ref": "E1"}]},
    "evidence": {"evidence": [{"id": "E1", "related_refs": ["F1", "C1"]}]},
}


def test_engagement_bundle_with_resolved_references_passes():
    assert validate_engagement_bundle(VALID_BUNDLE) == []


def test_dangling_asset_surface_candidate_and_validation_refs_are_rejected():
    bundle = {
        "assets": {"assets": []},
        "surfaces": {"surfaces": [{"id": "S1", "asset_id": "A-MISSING"}]},
        "candidates": {"candidates": [{"id": "C1", "surface_id": "S-MISSING", "validation_ref": "V-MISSING"}]},
        "validations": {"validations": [{"id": "V1", "candidate_ref": "C-MISSING", "finding_ref": "F-MISSING"}]},
        "findings": {"id": "F1"},
    }
    errors = validate_engagement_bundle(bundle)
    assert any("asset_id" in error for error in errors)
    assert any("surface_id" in error for error in errors)
    assert any("validation_ref" in error for error in errors)
    assert any("candidate_ref" in error for error in errors)
    assert any("finding_ref" in error for error in errors)


def test_cleanup_submission_and_evidence_links_are_checked():
    bundle = {
        "sessions": {"sessions": [{"id": "SS1", "target_ref": "UNKNOWN"}]},
        "cleanups": {"cleanups": [{"id": "CL1", "session_ref": "SS-MISSING"}]},
        "submissions": {"submissions": [{"id": "SUB1", "finding_ref": "F-MISSING", "evidence_ref": "E-MISSING"}]},
        "evidence": {"evidence": [{"id": "E1", "related_refs": ["UNKNOWN-REF"]}]},
    }
    errors = validate_engagement_bundle(bundle)
    assert any("target_ref" in error for error in errors)
    assert any("session_ref" in error for error in errors)
    assert any("finding_ref" in error for error in errors)
    assert any("evidence_ref" in error for error in errors)
    assert any("related reference" in error for error in errors)
