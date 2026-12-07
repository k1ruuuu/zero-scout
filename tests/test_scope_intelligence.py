from datetime import datetime, timezone

from zero_scout.scopes import evaluate_redirect_chain, evaluate_scope, validate_scope_snapshot

NOW = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)

SNAPSHOT = {
    "scope_id": "program-001",
    "program": "Example Security Program",
    "source_ref": "https://example.test/security",
    "fetched_at": "2026-12-07T10:00:00Z",
    "expires_at": "2026-12-08T10:00:00Z",
    "entries": [
        {
            "id": "root",
            "pattern": "*.example.test",
            "asset_type": "domain",
            "disposition": "include",
            "authorization_ref": "program-001",
            "allowed_techniques": ["passive", "active_read_only"],
        },
        {
            "id": "excluded",
            "pattern": "admin.example.test",
            "asset_type": "hostname",
            "disposition": "exclude",
        },
    ],
}


def test_valid_scope_snapshot_passes():
    assert validate_scope_snapshot(SNAPSHOT) == []


def test_wildcard_matches_subdomain_but_not_apex():
    subdomain = evaluate_scope(SNAPSHOT, "api.example.test", target_type="hostname", technique="active_read_only", now=NOW)
    apex = evaluate_scope(SNAPSHOT, "example.test", target_type="hostname", technique="passive", now=NOW)
    assert subdomain["scope_status"] == "in-scope"
    assert subdomain["technique_authorized"] is True
    assert apex["scope_status"] == "uncertain"


def test_explicit_exclusion_overrides_inclusion():
    result = evaluate_scope(SNAPSHOT, "admin.example.test", target_type="hostname", technique="passive", now=NOW)
    assert result["scope_status"] == "out-of-scope"
    assert result["technique_authorized"] is False


def test_unlisted_active_technique_is_not_authorized():
    result = evaluate_scope(SNAPSHOT, "api.example.test", target_type="hostname", technique="controlled_state_change", now=NOW)
    assert result["scope_status"] == "in-scope"
    assert result["technique_authorized"] is False


def test_expired_snapshot_fails_closed():
    expired = dict(SNAPSHOT, expires_at="2026-12-07T11:00:00Z")
    result = evaluate_scope(expired, "api.example.test", target_type="hostname", now=NOW)
    assert result["scope_status"] == "uncertain"
    assert result["technique_authorized"] is False


def test_parent_exclusion_is_inherited():
    data = dict(SNAPSHOT)
    data["entries"] = [
        {"id": "parent", "pattern": "example.test", "asset_type": "domain", "disposition": "exclude"},
        {"id": "child", "pattern": "api.example.test", "asset_type": "hostname", "disposition": "include", "authorization_ref": "program-001", "parent_id": "parent"},
    ]
    result = evaluate_scope(data, "api.example.test", target_type="hostname", now=NOW)
    assert result["scope_status"] == "out-of-scope"


def test_missing_authorization_ref_is_rejected():
    data = dict(SNAPSHOT)
    data["entries"] = [dict(SNAPSHOT["entries"][0], authorization_ref="")]
    assert any("authorization_ref" in error for error in validate_scope_snapshot(data))


def test_parent_reference_cycles_are_rejected():
    data = dict(SNAPSHOT)
    data["entries"] = [
        {"id": "one", "pattern": "one.example.test", "asset_type": "hostname", "disposition": "exclude", "parent_id": "two"},
        {"id": "two", "pattern": "two.example.test", "asset_type": "hostname", "disposition": "exclude", "parent_id": "one"},
    ]
    assert any("parent cycle" in error for error in validate_scope_snapshot(data))



def test_redirect_chain_stops_before_out_of_scope_destination():
    result = evaluate_redirect_chain(
        SNAPSHOT,
        ["https://api.example.test/start", "https://third-party.test/landing"],
        technique="active_read_only",
        now=NOW,
    )
    assert result["allowed"] is False
    assert result["blocked_at"] == 1
    assert result["checked"][0]["scope_status"] == "in-scope"
    assert result["checked"][1]["scope_status"] == "uncertain"
