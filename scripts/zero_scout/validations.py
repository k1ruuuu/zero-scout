from __future__ import annotations

from pathlib import Path
from typing import Any

from .schema_tools import load_yaml, records, summarize_by, validate_collection
from .validate import load_yaml_file

GATE_FIELDS = (
    "gate_scope",
    "gate_reproducibility",
    "gate_boundary",
    "gate_impact",
    "gate_attacker_position",
    "gate_assumptions",
    "gate_evidence",
)


def load_validations(path: str | Path) -> Any:
    return load_yaml(path)


def schema() -> dict:
    return load_yaml_file(".agents/contracts/validation-schema.yaml")


def validate_validations(data: Any, validation_schema: dict | None = None) -> list[str]:
    validation_schema = validation_schema or schema()
    if not isinstance(data, dict):
        return ["validation record inventory must be a mapping"]

    errors = validate_collection(
        data,
        validation_schema,
        item_key="validations",
        required_key="validation_required",
    )
    for index, record in enumerate(records(data, "validations")):
        if not isinstance(record, dict):
            continue
        label = f"validations[{index}]"
        for gate in GATE_FIELDS:
            if gate in record and not isinstance(record[gate], bool):
                errors.append(f"{label}: {gate} must be a boolean")

        tier = record.get("poc_tier")
        if tier == "prohibited":
            errors.append(f"{label}: poc tier 'prohibited' is never valid")
        if tier in ("controlled-state", "high-impact") and not record.get("isolation_ref"):
            errors.append(f"{label}: {tier} PoC requires an isolation_ref")

        status = record.get("status")
        if status == "passed":
            missing = [gate for gate in GATE_FIELDS if record.get(gate) is not True]
            if missing:
                errors.append(f"{label}: passed requires all seven gate answers true ({', '.join(missing)})")
            if not record.get("finding_ref"):
                errors.append(f"{label}: passed requires a finding_ref")
        elif status == "failed" and not record.get("notes"):
            errors.append(f"{label}: failed validation requires a reason in notes")
    return errors


def summarize(data: dict) -> str:
    return summarize_by(data.get("validations") or [], label="validations", group_key="status")
