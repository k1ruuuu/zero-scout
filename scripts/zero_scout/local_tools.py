"""Offline, fixed-function adapters for review and reporting metadata.

These functions accept supplied records only. No target, subprocess, file path,
network endpoint or dynamically loaded tool is accepted.
"""
from __future__ import annotations

from typing import Any
from .findings import validate_findings
from .evidence import validate_evidence_bundle
from .validations import validate_validations
from .scoring import score_vector
from .report_bundle import build_report

def validate_record(kind: str, record: dict[str, Any]) -> dict:
    validators = {
        "finding": validate_findings,
        "validation": validate_validations,
        "evidence": validate_evidence_bundle,
    }
    if kind not in validators:
        raise ValueError("unsupported local record type")
    try:
        errors = validators[kind](record)
    except (TypeError, ValueError, AttributeError, KeyError):
        return {"valid": False, "error_count": 1, "errors": ["malformed record"]}
    # Do not echo supplied secrets or arbitrary content into agent logs.
    return {"valid": not errors, "error_count": len(errors),
            "errors": [] if not errors else ["record failed validation; review locally"]}

def calculate_cvss(vector: str) -> dict:
    return score_vector(vector)

def prepare_report(bundle: dict[str, Any]) -> dict:
    try:
        return {"ok": True, "report": build_report(bundle)}
    except (ValueError, TypeError, KeyError, AttributeError):
        return {"ok": False, "error": "invalid or incomplete report bundle"}
