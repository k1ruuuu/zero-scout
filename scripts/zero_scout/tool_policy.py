from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

HIGH_RISK_TECHNIQUES = {"controlled_state_change", "high_impact_validation"}


def load_tool_registry(path: str | Path = "integrations/tools.yaml") -> dict[str, Any]:
    with Path(path).open(encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def validate_tool_request(
    request: dict[str, Any],
    *,
    scope_decision: dict[str, Any],
    authorization: dict[str, Any],
    registry: dict[str, Any] | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Authorize a structured tool request. This function never executes a process."""
    registry = load_tool_registry() if registry is None else registry
    now = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    tools = {item.get("id"): item for item in registry.get("tools") or [] if isinstance(item, dict)}
    tool_id = request.get("tool_id")
    tool = tools.get(tool_id)
    if not tool:
        return {"allowed": False, "reason": "unknown_tool", "tool_id": tool_id}

    if tool.get("status") != "available":
        return {"allowed": False, "reason": "tool_not_implemented", "tool_id": tool_id}

    if request.get("phase") != tool.get("phase"):
        return {"allowed": False, "reason": "phase_mismatch", "tool_id": tool_id}

    target = request.get("target")
    if not isinstance(target, str) or not target.strip():
        return {"allowed": False, "reason": "missing_target", "tool_id": tool_id}

    if scope_decision.get("target") != target:
        return {"allowed": False, "reason": "scope_decision_target_mismatch", "tool_id": tool_id}
    if scope_decision.get("scope_status") != "in-scope":
        return {"allowed": False, "reason": "target_not_in_scope", "tool_id": tool_id}
    if scope_decision.get("technique_authorized") is not True:
        return {"allowed": False, "reason": "technique_not_authorized", "tool_id": tool_id}

    authorization_ref = request.get("authorization_ref")
    authorized_targets = authorization.get("authorized_targets")
    authorized_techniques = authorization.get("authorized_techniques")
    authorized_phases = authorization.get("authorized_phases")
    if not isinstance(authorized_targets, list) or target not in authorized_targets:
        return {"allowed": False, "reason": "target_not_in_written_authorization", "tool_id": tool_id}
    if not isinstance(authorized_phases, list) or request.get("phase") not in authorized_phases:
        return {"allowed": False, "reason": "phase_not_in_written_authorization", "tool_id": tool_id}
    if (
        authorization.get("approved") is not True
        or not authorization_ref
        or authorization.get("authorization_ref") != authorization_ref
    ):
        return {"allowed": False, "reason": "written_authorization_missing_or_mismatched", "tool_id": tool_id}

    expires_at = authorization.get("expires_at")
    try:
        expiry = datetime.fromisoformat(str(expires_at).replace("Z", "+00:00"))
        if expiry.tzinfo is None or expiry <= now:
            raise ValueError("expired or timezone missing")
    except (TypeError, ValueError):
        return {"allowed": False, "reason": "authorization_expired_or_invalid", "tool_id": tool_id}

    technique = request.get("technique", "passive")
    allowed_techniques = scope_decision.get("allowed_techniques") or ["passive"]
    if (
        not isinstance(allowed_techniques, list)
        or technique not in allowed_techniques
        or not isinstance(authorized_techniques, list)
        or technique not in authorized_techniques
    ):
        return {"allowed": False, "reason": "technique_missing_from_scope_allowlist", "tool_id": tool_id}

    if technique in HIGH_RISK_TECHNIQUES:
        if authorization.get("human_approved") is not True or not authorization.get("human_approval_ref"):
            return {"allowed": False, "reason": "high_risk_human_approval_required", "tool_id": tool_id}

    policy = registry.get("policy") or {}
    request_count = request.get("request_count", 1)
    maximum = policy.get("max_requests_per_invocation", 1)
    if not isinstance(request_count, int) or request_count < 1 or not isinstance(maximum, int) or request_count > maximum:
        return {"allowed": False, "reason": "request_budget_exceeded_or_invalid", "tool_id": tool_id}

    if "command" in request or request.get("shell") is True:
        return {"allowed": False, "reason": "arbitrary_shell_execution_forbidden", "tool_id": tool_id}
    concurrency = request.get("concurrency", 1)
    maximum_concurrency = policy.get("max_concurrency_per_target", 1)
    if not isinstance(concurrency, int) or concurrency < 1 or concurrency > maximum_concurrency:
        return {"allowed": False, "reason": "concurrency_limit_exceeded_or_invalid", "tool_id": tool_id}
    argv = request.get("argv") or []
    if not isinstance(argv, list) or any(not isinstance(arg, str) for arg in argv):
        return {"allowed": False, "reason": "argv_must_be_a_list_of_strings", "tool_id": tool_id}

    return {
        "allowed": True,
        "reason": "all_policy_gates_passed",
        "tool_id": tool_id,
        "phase": tool.get("phase"),
        "target": target,
        "authorization_ref": authorization_ref,
        "output_schema": tool.get("output_schema"),
        "execution_mode": "structured-argv-no-shell",
        "argv": argv,
        "request_count": request_count,
    }
