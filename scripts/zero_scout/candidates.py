from __future__ import annotations

from pathlib import Path
from typing import Any

from .schema_tools import load_yaml, summarize_by, validate_collection, validate_status_requirements
from .validate import load_yaml_file
from .taxonomy import validate_candidate_classes


def load_candidates(path: str | Path) -> Any:
    return load_yaml(path)


def schema() -> dict:
    return load_yaml_file(".agents/contracts/candidate-schema.yaml")


def validate_candidates(data: Any, candidate_schema: dict | None = None) -> list[str]:
    candidate_schema = candidate_schema or schema()
    if not isinstance(data, dict):
        return ["candidate inventory must be a mapping"]

    errors = validate_collection(
        data,
        candidate_schema,
        item_key="candidates",
        required_key="candidate_required",
    )
    errors.extend(
        validate_status_requirements(data, item_key="candidates", noun="candidate")
    )
    errors.extend(validate_candidate_classes(data))
    items = data.get("candidates")
    if isinstance(items, list):
        for index, item in enumerate(items):
            if not isinstance(item, dict):
                continue
            label = f"candidates[{index}]"
            if "control_observation" not in item:
                if "control_evidence_ref" in item:
                    errors.append(f"{label}: control_evidence_ref requires control_observation")
                continue
            outcome = item.get("control_observation")
            evidence = item.get("control_evidence_ref")
            if not isinstance(evidence, str) or not evidence.strip():
                errors.append(f"{label}: control_observation requires control_evidence_ref")
            allowed = ("hypothesis", "killed") if outcome in ("expected-behavior", "false-positive") else ("hypothesis",)
            if item.get("status") not in allowed:
                errors.append(f"{label}: control_observation cannot support lifecycle status {item.get('status')}")
    return errors


def summarize(data: dict) -> str:
    return summarize_by(data.get("candidates") or [], label="candidates", group_key="status")
