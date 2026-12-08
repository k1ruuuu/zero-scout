from __future__ import annotations

import json
import re
from hashlib import sha256
from pathlib import Path
from typing import Any

from .schema_tools import load_yaml, validate_collection
from .validate import load_yaml_file

DIGEST = re.compile(r"[a-f0-9]{64}")


def load_inventory(path: str | Path) -> Any:
    return load_yaml(path)


def schema() -> dict:
    return load_yaml_file(".agents/contracts/dedup-schema.yaml")


def normalize(value: Any) -> str:
    return " ".join(str(value).split()).casefold()


def fingerprints(record: dict) -> dict[str, str]:
    root_fields = [normalize(record[key]) for key in ("component", "endpoint", "root_cause", "class")]
    root = sha256(json.dumps(root_fields, separators=(",", ":")).encode()).hexdigest()
    digests = sorted(set(record["evidence_digests"]))
    evidence = sha256(json.dumps(digests, separators=(",", ":")).encode()).hexdigest()
    return {"root_fingerprint": root, "evidence_fingerprint": evidence}


def deduplicate(data: Any, dedup_schema: dict | None = None) -> tuple[list[str], dict]:
    dedup_schema = dedup_schema or schema()
    if not isinstance(data, dict):
        return ["dedup inventory must be a mapping"], {}

    errors = validate_collection(data, dedup_schema, item_key="records", required_key="record_required")
    records = data.get("records") or []
    if isinstance(records, list):
        for index, record in enumerate(records):
            if not isinstance(record, dict):
                continue
            digests = record.get("evidence_digests")
            if not isinstance(digests, list) or any(not isinstance(value, str) or not DIGEST.fullmatch(value) for value in digests):
                errors.append(f"records[{index}]: evidence_digests must be lowercase SHA-256 values")
    if errors:
        return errors, {}

    analyzed = []
    groups: dict[str, list[str]] = {}
    for record in records:
        marks = fingerprints(record)
        analyzed.append({"id": record["id"], **marks})
        groups.setdefault(marks["root_fingerprint"], []).append(record["id"])

    possible = [sorted(ids) for ids in groups.values() if len(ids) > 1]
    return [], {
        "schema_version": 1,
        "records": analyzed,
        "possible_duplicates": sorted(possible),
        "decision": "human review required",
    }
