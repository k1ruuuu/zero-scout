from __future__ import annotations

import hashlib
import json
import re
from typing import Any


def _normalize(value: Any) -> str:
    return re.sub(r"\s+", " ", str(value or "").strip().casefold()).rstrip("/")


def classify_candidate(candidate: dict[str, Any], context: dict[str, Any]) -> dict[str, Any]:
    """Classify evidence quality; this never confirms or submits a vulnerability."""
    reasons: list[str] = []
    scope_status = context.get("scope_status", "uncertain")
    if scope_status != "in-scope":
        classification = "not_in_scope"
        reasons.append("target is not positively included in the current scope snapshot")
    elif context.get("technique_authorized") is not True:
        classification = "insufficient_evidence"
        reasons.append("the proposed technique is not explicitly authorized")
    elif context.get("duplicate_of"):
        classification = "duplicate_root_cause"
        reasons.append(f"candidate correlates with existing root cause {context['duplicate_of']}")
    elif context.get("configuration_issue_confirmed") is True:
        classification = "configuration_issue"
        reasons.append("evidence indicates a configuration issue rather than a product vulnerability")
    elif context.get("expected_behavior_confirmed") is True:
        classification = "expected_behavior"
        reasons.append("observed behavior matches documented or intended behavior")
    elif (
        context.get("scanner_generated") is True
        and context.get("disproved_by_manual_test") is True
    ):
        classification = "scanner_false_positive"
        reasons.append("manual verification disproved the scanner-generated alert")
    elif context.get("reproduced") is True and context.get("boundary_crossed") is True:
        classification = "likely_vulnerability"
        reasons.append("behavior reproduced and a security boundary crossing was observed")
    else:
        classification = "insufficient_evidence"
        if context.get("reproduced") is not True:
            reasons.append("behavior has not been reproduced")
        if context.get("boundary_crossed") is not True:
            reasons.append("a security boundary crossing has not been demonstrated")

    return {
        "candidate_id": candidate.get("id"),
        "classification": classification,
        "reasons": reasons,
        "p06_validation_required": True,
        "reportable": False,
    }


def finding_fingerprint(finding: dict[str, Any]) -> str | None:
    """Return a conservative fingerprint; ambiguous findings are not auto-deduplicated."""
    root_cause = finding.get("root_cause_key") or finding.get("root_cause")
    target = finding.get("target")
    weakness = finding.get("class")
    component = finding.get("affected_component") or finding.get("component")
    if not all((root_cause, target, weakness, component)):
        return None

    payload = {
        "root_cause": _normalize(root_cause),
        "target": _normalize(target),
        "class": _normalize(weakness),
        "component": _normalize(component),
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def deduplicate_findings(findings: list[dict[str, Any]]) -> dict[str, Any]:
    groups: dict[str, list[dict[str, Any]]] = {}
    ungrouped: list[str] = []
    for finding in findings:
        if not isinstance(finding, dict):
            continue
        fingerprint = finding_fingerprint(finding)
        if fingerprint is None:
            ungrouped.append(str(finding.get("id", "unknown")))
            continue
        groups.setdefault(fingerprint, []).append(finding)

    duplicates = [
        {
            "fingerprint": fingerprint,
            "primary_id": items[0].get("id"),
            "duplicate_ids": [item.get("id") for item in items[1:]],
            "finding_ids": [item.get("id") for item in items],
        }
        for fingerprint, items in sorted(groups.items())
        if len(items) > 1
    ]
    return {
        "duplicate_groups": duplicates,
        "unique_groups": sum(1 for items in groups.values() if len(items) == 1),
        "unfingerprinted_ids": ungrouped,
        "automatic_merge": False,
    }


def plan_next_research_action(
    *,
    scope_status: str,
    authorized_techniques: list[str],
    available_techniques: list[str],
    attempts: list[dict[str, Any]],
) -> dict[str, Any]:
    """Suggest a distinct next research step without executing a probe."""
    if scope_status != "in-scope":
        return {"action": "stop", "reason": "target is not confirmed in scope"}
    if not isinstance(authorized_techniques, list) or not authorized_techniques:
        return {"action": "request_authorization", "reason": "no explicit technique allowlist was supplied"}
    if any(item.get("outcome") == "confirmed" for item in attempts):
        return {"action": "handoff_p06", "reason": "a candidate has a confirmed boundary observation"}
    if any(item.get("outcome") == "blocked" for item in attempts):
        return {"action": "clarify_scope_or_constraints", "reason": "a prior attempt encountered an authorization or safety block"}
    if attempts and all(item.get("outcome") == "duplicate" for item in attempts):
        return {"action": "correlate_existing_root_cause", "reason": "all recorded attempts map to existing findings"}

    available_techniques = [technique for technique in available_techniques if technique in authorized_techniques]
    attempted = {
        (item.get("technique"), item.get("variant", "default"))
        for item in attempts
    }
    variants = ["default", "alternate"]
    for technique in available_techniques:
        for variant in variants:
            if (technique, variant) not in attempted:
                return {
                    "action": "research_distinct_hypothesis",
                    "technique": technique,
                    "variant": variant,
                    "reason": "avoids repeating an already recorded technique/variant pair",
                }
    return {
        "action": "revise_hypothesis_or_park",
        "reason": "no untried authorized technique/variant remains",
    }
