from datetime import datetime, timezone

from integrations.policy import validate_tool_request

NOW = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)

REGISTRY = {
    "policy": {"max_requests_per_invocation": 10},
    "tools": [
        {
            "id": "zs.tool.enumerate",
            "status": "available",
            "phase": "P03",
            "output_schema": "zs.schema.surface",
        }
    ],
}

REQUEST = {
    "tool_id": "zs.tool.enumerate",
    "phase": "P03",
    "target": "api.example.test",
    "authorization_ref": "AUTH-001",
    "technique": "active_read_only",
    "request_count": 5,
    "argv": ["--target", "api.example.test"],
}

SCOPE = {
    "target": "api.example.test",
    "scope_status": "in-scope",
    "technique_authorized": True,
    "allowed_techniques": ["passive", "active_read_only"],
}

AUTH = {
    "approved": True,
    "authorization_ref": "AUTH-001",
    "authorized_targets": ["api.example.test"],
    "authorized_techniques": ["active_read_only", "controlled_state_change"],
    "authorized_phases": ["P03"],
    "expires_at": "2026-12-08T12:00:00Z",
}


def test_structured_authorized_request_passes_without_execution():
    result = validate_tool_request(REQUEST, scope_decision=SCOPE, authorization=AUTH, registry=REGISTRY, now=NOW)
    assert result["allowed"] is True
    assert result["execution_mode"] == "structured-argv-no-shell"
    assert result["output_schema"] == "zs.schema.surface"


def test_contract_only_tool_is_never_executable():
    registry = {"tools": [{"id": "zs.tool.enumerate", "status": "contract-only", "phase": "P03"}]}
    result = validate_tool_request(REQUEST, scope_decision=SCOPE, authorization=AUTH, registry=registry, now=NOW)
    assert result["allowed"] is False
    assert result["reason"] == "tool_not_implemented"


def test_missing_scope_or_authorization_is_denied():
    no_scope = validate_tool_request(REQUEST, scope_decision={"target": "api.example.test", "scope_status": "uncertain"}, authorization=AUTH, registry=REGISTRY, now=NOW)
    no_auth = validate_tool_request(REQUEST, scope_decision=SCOPE, authorization={"approved": False, "authorized_targets": ["api.example.test"], "authorized_techniques": ["active_read_only"], "authorized_phases": ["P03"]}, registry=REGISTRY, now=NOW)
    assert no_scope["reason"] == "target_not_in_scope"
    assert no_auth["reason"] == "written_authorization_missing_or_mismatched"


def test_high_risk_technique_requires_human_approval():
    request = dict(REQUEST, technique="controlled_state_change")
    scope = dict(SCOPE, allowed_techniques=["controlled_state_change"])
    denied = validate_tool_request(request, scope_decision=scope, authorization=AUTH, registry=REGISTRY, now=NOW)
    approved = validate_tool_request(
        request,
        scope_decision=scope,
        authorization=dict(AUTH, human_approved=True, human_approval_ref="APPROVAL-001"),
        registry=REGISTRY,
        now=NOW,
    )
    assert denied["reason"] == "high_risk_human_approval_required"
    assert approved["allowed"] is True


def test_request_budget_and_shell_execution_are_denied():
    over_budget = validate_tool_request(dict(REQUEST, request_count=11), scope_decision=SCOPE, authorization=AUTH, registry=REGISTRY, now=NOW)
    shell = validate_tool_request(dict(REQUEST, command="curl target"), scope_decision=SCOPE, authorization=AUTH, registry=REGISTRY, now=NOW)
    assert over_budget["reason"] == "request_budget_exceeded_or_invalid"
    assert shell["reason"] == "arbitrary_shell_execution_forbidden"


def test_expired_authorization_is_denied():
    expired = dict(AUTH, expires_at="2026-12-07T11:00:00Z")
    result = validate_tool_request(REQUEST, scope_decision=SCOPE, authorization=expired, registry=REGISTRY, now=NOW)
    assert result["reason"] == "authorization_expired_or_invalid"
