from __future__ import annotations

import copy
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from .schema_tools import load_yaml, _find_forbidden_keys, _normalized_key, FORBIDDEN_KEYS
from .validate import load_yaml_file


RUNTIME_PHASES = {f"P{number:02d}" for number in range(1, 11)}
PHASE_STATUSES = {"not_started", "in_progress", "completed", "skipped", "blocked"}
STEP_STATUSES = {"pending", "completed", "skipped", "blocked"}


def load_engagement_state(path: str | Path) -> Any:
    return load_yaml(path)


def schema() -> dict:
    return load_yaml_file(".agents/contracts/engagement-state-schema.yaml")


def validate_engagement_state(data: Any) -> list[str]:
    if not isinstance(data, dict):
        return ["engagement state must be a mapping"]
    errors: list[str] = []
    for field in schema().get("top_level_required") or []:
        if field not in data or data[field] in (None, ""):
            errors.append(f"missing state field '{field}'")

    for field in ("created_at", "updated_at"):
        value = data.get(field)
        try:
            parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                raise ValueError("timezone missing")
        except (TypeError, ValueError):
            errors.append(f"{field} must be ISO-8601 with timezone")

    current = data.get("current_phase")
    if not isinstance(current, str) or current not in RUNTIME_PHASES:
        errors.append("current_phase must be a runtime phase P01-P10")

    phase_status = data.get("phase_status") or {}
    if not isinstance(phase_status, dict):
        errors.append("phase_status must be a mapping")
    else:
        for phase, status in phase_status.items():
            if phase not in RUNTIME_PHASES:
                errors.append(f"phase_status contains invalid phase '{phase}'")
            if status not in PHASE_STATUSES:
                errors.append(f"phase_status[{phase}] has invalid status '{status}'")

    step_status = data.get("step_status") or {}
    if not isinstance(step_status, dict):
        errors.append("step_status must be a mapping")
    else:
        for step, status in step_status.items():
            if not isinstance(step, str) or ":" not in step:
                errors.append(f"invalid step status key '{step}'")
            if status not in STEP_STATUSES:
                errors.append(f"step_status[{step}] has invalid status '{status}'")

    for field in ("evidence_refs", "finding_refs"):
        if not isinstance(data.get(field), list):
            errors.append(f"{field} must be a list")

    attempts = data.get("research_attempts") or []
    if not isinstance(attempts, list):
        errors.append("research_attempts must be a list")
    else:
        attempt_ids: set[str] = set()
        for index, attempt in enumerate(attempts):
            if not isinstance(attempt, dict):
                errors.append(f"research_attempts[{index}] must be a mapping")
                continue
            for field in ("id", "hypothesis_id", "technique", "variant", "outcome", "attempted_at"):
                if attempt.get(field) in (None, ""):
                    errors.append(f"research_attempts[{index}] missing {field}")
            attempt_id = attempt.get("id")
            if isinstance(attempt_id, str) and attempt_id in attempt_ids:
                errors.append(f"research_attempts[{index}] duplicate id {attempt_id}")
            elif isinstance(attempt_id, str):
                attempt_ids.add(attempt_id)
            if attempt.get("outcome") not in {"confirmed", "rejected", "inconclusive", "blocked", "duplicate"}:
                errors.append(f"research_attempts[{index}] has invalid outcome")
            try:
                attempted_at = datetime.fromisoformat(str(attempt.get("attempted_at")).replace("Z", "+00:00"))
                if attempted_at.tzinfo is None:
                    raise ValueError("timezone missing")
            except (TypeError, ValueError):
                errors.append(f"research_attempts[{index}].attempted_at must include timezone")

    checkpoint = data.get("last_checkpoint")
    if checkpoint and not isinstance(checkpoint, dict):
        errors.append("last_checkpoint must be a mapping")
    elif checkpoint:
        if checkpoint.get("phase") not in RUNTIME_PHASES:
            errors.append("last_checkpoint.phase must be P01-P10")
        try:
            parsed = datetime.fromisoformat(str(checkpoint.get("timestamp")).replace("Z", "+00:00"))
            if parsed.tzinfo is None:
                raise ValueError("timezone missing")
        except (TypeError, ValueError):
            errors.append("last_checkpoint.timestamp must be ISO-8601 with timezone")

    try:
        created = datetime.fromisoformat(str(data.get("created_at")).replace("Z", "+00:00"))
        updated = datetime.fromisoformat(str(data.get("updated_at")).replace("Z", "+00:00"))
        if created.tzinfo and updated.tzinfo and updated < created:
            errors.append("updated_at cannot be earlier than created_at")
    except (TypeError, ValueError):
        pass

    forbidden = {_normalized_key(key) for key in FORBIDDEN_KEYS}
    errors.extend(_find_forbidden_keys(data, "state", forbidden))
    return errors


def checkpoint_state(
    state: dict[str, Any],
    *,
    phase: str,
    step: str,
    result: str,
    timestamp: str | None = None,
    evidence_refs: list[str] | None = None,
    finding_refs: list[str] | None = None,
) -> dict[str, Any]:
    if phase not in RUNTIME_PHASES:
        raise ValueError(f"unknown runtime phase: {phase}")
    if result not in STEP_STATUSES - {"pending"}:
        raise ValueError(f"invalid checkpoint result: {result}")
    timestamp = timestamp or datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("checkpoint timestamp must include timezone")

    updated = copy.deepcopy(state)
    updated.setdefault("phase_status", {})
    updated.setdefault("step_status", {})
    updated.setdefault("evidence_refs", [])
    updated.setdefault("finding_refs", [])
    updated["current_phase"] = phase
    updated["phase_status"][phase] = "blocked" if result == "blocked" else "in_progress"
    if result == "completed":
        updated["step_status"][f"{phase}:{step}"] = "completed"
    elif result == "skipped":
        updated["step_status"][f"{phase}:{step}"] = "skipped"
    else:
        updated["step_status"][f"{phase}:{step}"] = "blocked"
    updated["updated_at"] = timestamp
    updated["last_checkpoint"] = {
        "phase": phase,
        "step": step,
        "result": result,
        "timestamp": timestamp,
    }
    for ref in evidence_refs or []:
        if ref not in updated["evidence_refs"]:
            updated["evidence_refs"].append(ref)
    for ref in finding_refs or []:
        if ref not in updated["finding_refs"]:
            updated["finding_refs"].append(ref)
    return updated


def mark_phase_complete(state: dict[str, Any], phase: str, timestamp: str | None = None) -> dict[str, Any]:
    if phase not in RUNTIME_PHASES:
        raise ValueError(f"unknown runtime phase: {phase}")
    updated = copy.deepcopy(state)
    updated.setdefault("phase_status", {})[phase] = "completed"
    updated["updated_at"] = timestamp or datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    return updated


def resume_plan(state: dict[str, Any]) -> dict[str, Any]:
    phase = state.get("current_phase")
    status = (state.get("phase_status") or {}).get(phase, "not_started")
    if phase not in RUNTIME_PHASES:
        return {"action": "invalid_state", "reason": "current phase is not a runtime phase"}
    if status == "blocked":
        return {"action": "clarify_before_resume", "phase": phase, "reason": "phase is blocked"}

    graph = load_yaml_file("workflows/phase-graph.yaml")
    phases = {item["id"]: item for item in graph.get("phases") or [] if item.get("id") in RUNTIME_PHASES}
    if status == "in_progress":
        workflow_path = phases.get(phase, {}).get("workflow")
        if not workflow_path:
            return {"action": "resume_phase", "phase": phase, "next_step": None}
        workflow = load_yaml_file(workflow_path)
        completed = state.get("step_status") or {}
        for step in workflow.get("steps") or []:
            step_key = f"{phase}:{step.get('id')}"
            if completed.get(step_key) not in {"completed", "skipped"}:
                return {
                    "action": "resume_phase",
                    "phase": phase,
                    "next_step": step.get("id"),
                    "preserve_evidence_refs": list(state.get("evidence_refs") or []),
                    "preserve_finding_refs": list(state.get("finding_refs") or []),
                    "preserve_research_attempts": copy.deepcopy(state.get("research_attempts") or []),
                }
        return {"action": "mark_phase_complete", "phase": phase}

    statuses = state.get("phase_status") or {}
    eligible = []
    for phase_id, item in phases.items():
        if item.get("integration_layer"):
            continue
        if statuses.get(phase_id) in {"completed", "skipped"}:
            continue
        dependencies = item.get("depends_on") or []
        if all(statuses.get(dependency) in {"completed", "skipped"} for dependency in dependencies):
            eligible.append(phase_id)
    return {
        "action": "continue_with_eligible_phases" if eligible else "engagement_complete",
        "eligible_phases": sorted(eligible),
        "preserve_evidence_refs": list(state.get("evidence_refs") or []),
        "preserve_finding_refs": list(state.get("finding_refs") or []),
        "preserve_research_attempts": copy.deepcopy(state.get("research_attempts") or []),
    }


def save_engagement_state(path: str | Path, state: dict[str, Any]) -> None:
    errors = validate_engagement_state(state)
    if errors:
        raise ValueError("invalid engagement state: " + "; ".join(errors))
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    serialized = yaml.safe_dump(state, sort_keys=False, allow_unicode=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{destination.name}.", dir=str(destination.parent), text=True)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(serialized)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, destination)
    except Exception:
        try:
            os.unlink(temporary)
        except OSError:
            pass
        raise



def record_research_attempt(state: dict[str, Any], attempt: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(attempt, dict):
        raise ValueError("research attempt must be a mapping")
    required = ("id", "hypothesis_id", "technique", "variant", "outcome", "attempted_at")
    missing = [field for field in required if attempt.get(field) in (None, "")]
    if missing:
        raise ValueError("research attempt missing: " + ", ".join(missing))
    if attempt.get("outcome") not in {"confirmed", "rejected", "inconclusive", "blocked", "duplicate"}:
        raise ValueError("research attempt has an invalid outcome")
    try:
        timestamp = datetime.fromisoformat(str(attempt["attempted_at"]).replace("Z", "+00:00"))
        if timestamp.tzinfo is None:
            raise ValueError("timezone missing")
    except (TypeError, ValueError) as exc:
        raise ValueError("attempted_at must be ISO-8601 with timezone") from exc

    updated = copy.deepcopy(state)
    attempts = updated.setdefault("research_attempts", [])
    if any(item.get("id") == attempt["id"] for item in attempts if isinstance(item, dict)):
        raise ValueError(f"research attempt ID already exists: {attempt['id']}")
    updated_attempt = copy.deepcopy(attempt)
    forbidden = {_normalized_key(key) for key in FORBIDDEN_KEYS}
    secret_errors = _find_forbidden_keys(updated_attempt, "research_attempt", forbidden)
    if secret_errors:
        raise ValueError("; ".join(secret_errors))
    if "evidence_refs" in updated_attempt and not isinstance(updated_attempt["evidence_refs"], list):
        raise ValueError("evidence_refs must be a list")
    attempts.append(updated_attempt)
    updated["updated_at"] = timestamp.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    return updated
