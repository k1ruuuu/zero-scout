from zero_scout.triage import (
    classify_candidate,
    deduplicate_findings,
    finding_fingerprint,
    plan_next_research_action,
)


def test_scanner_alert_without_manual_reproduction_is_not_promoted():
    result = classify_candidate(
        {"id": "C1"},
        {"scope_status": "in-scope", "technique_authorized": True, "scanner_generated": True},
    )
    assert result["classification"] == "insufficient_evidence"
    assert result["reportable"] is False


def test_manual_disproof_classifies_scanner_false_positive():
    result = classify_candidate(
        {"id": "C2"},
        {
            "scope_status": "in-scope",
            "technique_authorized": True,
            "scanner_generated": True,
            "disproved_by_manual_test": True,
        },
    )
    assert result["classification"] == "scanner_false_positive"


def test_reproduced_boundary_crossing_still_requires_p06():
    result = classify_candidate(
        {"id": "C3"},
        {
            "scope_status": "in-scope",
            "technique_authorized": True,
            "reproduced": True,
            "boundary_crossed": True,
        },
    )
    assert result["classification"] == "likely_vulnerability"
    assert result["p06_validation_required"] is True
    assert result["reportable"] is False


def test_scope_or_expected_behavior_prevents_promotion():
    out_of_scope = classify_candidate({"id": "C4"}, {"scope_status": "uncertain"})
    expected = classify_candidate(
        {"id": "C5"},
        {"scope_status": "in-scope", "technique_authorized": True, "expected_behavior_confirmed": True},
    )
    assert out_of_scope["classification"] == "not_in_scope"
    assert expected["classification"] == "expected_behavior"


def test_finding_fingerprint_requires_strong_root_cause_fields():
    assert finding_fingerprint({"id": "F1", "title": "possible IDOR"}) is None
    first = {
        "id": "F1",
        "root_cause_key": "missing-owner-check",
        "target": "https://api.example.test",
        "class": "IDOR",
        "affected_component": "GET /v1/profile",
    }
    second = {
        "id": "F2",
        "root_cause_key": "missing-owner-check",
        "target": "https://api.example.test/",
        "class": "idor",
        "affected_component": "get /v1/profile",
    }
    assert finding_fingerprint(first) == finding_fingerprint(second)


def test_dedup_groups_related_findings_without_merging_them():
    findings = [
        {"id": "F1", "root_cause_key": "root-a", "target": "api.example.test", "class": "IDOR", "component": "profile"},
        {"id": "F2", "root_cause_key": "root-a", "target": "api.example.test", "class": "IDOR", "component": "profile"},
        {"id": "F3", "title": "incomplete root cause"},
    ]
    result = deduplicate_findings(findings)
    assert result["duplicate_groups"][0]["finding_ids"] == ["F1", "F2"]
    assert result["unfingerprinted_ids"] == ["F3"]
    assert result["automatic_merge"] is False


def test_adaptive_plan_avoids_repeating_attempts():
    result = plan_next_research_action(
        scope_status="in-scope",
        authorized_techniques=["read_only_compare", "role_matrix"],
        available_techniques=["read_only_compare", "role_matrix"],
        attempts=[{"technique": "read_only_compare", "variant": "default", "outcome": "rejected"}],
    )
    assert result["action"] == "research_distinct_hypothesis"
    assert (result["technique"], result["variant"]) == ("read_only_compare", "alternate")


def test_adaptive_plan_stops_on_scope_or_authorization_block():
    blocked = plan_next_research_action(
        scope_status="in-scope",
        authorized_techniques=["read_only_compare"],
        available_techniques=["read_only_compare"],
        attempts=[{"technique": "read_only_compare", "outcome": "blocked"}],
    )
    out_of_scope = plan_next_research_action(
        scope_status="out-of-scope",
        authorized_techniques=["read_only_compare"],
        available_techniques=["read_only_compare"],
        attempts=[],
    )
    assert blocked["action"] == "clarify_scope_or_constraints"
    assert out_of_scope["action"] == "stop"
