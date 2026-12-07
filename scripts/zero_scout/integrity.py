from __future__ import annotations

from typing import Any


COLLECTION_KEYS = {
    "assets": "assets",
    "surfaces": "surfaces",
    "candidates": "candidates",
    "source_leads": "leads",
    "validations": "validations",
    "sessions": "sessions",
    "cleanups": "cleanups",
    "submissions": "submissions",
    "evidence": "evidence",
}


def _records(bundle: dict[str, Any], name: str) -> list[dict[str, Any]]:
    value = bundle.get(name)
    if name == "findings":
        if isinstance(value, list):
            return [item for item in value if isinstance(item, dict)]
        if isinstance(value, dict) and isinstance(value.get("findings"), list):
            return [item for item in value["findings"] if isinstance(item, dict)]
        return [value] if isinstance(value, dict) and value.get("id") else []
    key = COLLECTION_KEYS.get(name, name)
    if isinstance(value, dict) and isinstance(value.get(key), list):
        return [item for item in value[key] if isinstance(item, dict)]
    if isinstance(value, list):
        return [item for item in value if isinstance(item, dict)]
    return []


def validate_engagement_bundle(bundle: Any) -> list[str]:
    """Validate cross-record references after each individual record schema passes."""
    if not isinstance(bundle, dict):
        return ["engagement bundle must be a mapping"]

    records = {name: _records(bundle, name) for name in (*COLLECTION_KEYS.keys(), "findings")}
    ids = {
        name: {str(item["id"]) for item in items if isinstance(item.get("id"), (str, int))}
        for name, items in records.items()
    }
    known_ids = set().union(*ids.values()) if ids else set()
    errors: list[str] = []

    def check(record_type: str, field: str, targets: set[str], index: int) -> None:
        record = records[record_type][index]
        reference = record.get(field)
        if reference in (None, ""):
            return
        if not isinstance(reference, str):
            errors.append(f"{record_type}[{index}]: {field} must be a string reference")
        elif reference not in targets:
            errors.append(f"{record_type}[{index}]: unresolved {field} '{reference}'")

    for index, _ in enumerate(records["surfaces"]):
        check("surfaces", "asset_id", ids["assets"], index)

    for index, _ in enumerate(records["candidates"]):
        check("candidates", "surface_id", ids["surfaces"], index)
        check("candidates", "validation_ref", ids["validations"], index)

    for index, _ in enumerate(records["source_leads"]):
        check("source_leads", "candidate_ref", ids["candidates"], index)
        check("source_leads", "validation_ref", ids["validations"], index)
        check("source_leads", "evidence_ref", ids["evidence"], index)

    for index, _ in enumerate(records["validations"]):
        check("validations", "candidate_ref", ids["candidates"], index)
        check("validations", "finding_ref", ids["findings"], index)

    for index, _ in enumerate(records["findings"]):
        check("findings", "candidate_ref", ids["candidates"], index)

    for index, _ in enumerate(records["sessions"]):
        check("sessions", "target_ref", ids["assets"] | ids["surfaces"], index)
        check("sessions", "cleanup_ref", ids["cleanups"], index)

    for index, _ in enumerate(records["cleanups"]):
        check("cleanups", "session_ref", ids["sessions"], index)

    for index, _ in enumerate(records["submissions"]):
        check("submissions", "finding_ref", ids["findings"], index)
        check("submissions", "evidence_ref", ids["evidence"], index)

    for index, evidence in enumerate(records["evidence"]):
        related = evidence.get("related_refs") or []
        if not isinstance(related, list):
            errors.append(f"evidence[{index}]: related_refs must be a list")
            continue
        for reference in related:
            if not isinstance(reference, str) or reference not in known_ids:
                errors.append(f"evidence[{index}]: unresolved related reference '{reference}'")

    return errors
