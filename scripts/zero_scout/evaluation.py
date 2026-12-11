"""Score supplied offline evidence-review decisions. Never invoke models or tools."""
from __future__ import annotations

from hashlib import sha256
import json
import re

from .review import DISPOSITIONS

MAX_CASES = 512
ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}")


def _digest(data):
    return sha256(json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def _text(value, limit=4096):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= limit


def _index(data, fields, kind):
    if (not isinstance(data, dict) or set(data) != {"schema_version", kind}
            or type(data["schema_version"]) is not int or data["schema_version"] != 1):
        raise ValueError(f"expected schema_version 1 and {kind}")
    rows = data[kind]
    if not isinstance(rows, list) or not 0 < len(rows) <= MAX_CASES:
        raise ValueError(f"{kind} must be a bounded nonempty list")
    result = {}
    for row in rows:
        if not isinstance(row, dict) or set(row) != fields:
            raise ValueError(f"invalid {kind} fields")
        identifier = row["id"]
        if not isinstance(identifier, str) or not ID.fullmatch(identifier) or identifier in result:
            raise ValueError(f"invalid or duplicate {kind} ID")
        result[identifier] = row
    return result


def validate_cases(data):
    cases = _index(data, {"id", "policy", "observation", "provenance"}, "cases")
    for row in cases.values():
        if row["provenance"] != "synthetic" or not all(_text(row[k]) for k in ("policy", "observation")):
            raise ValueError("cases require synthetic provenance and bounded policy/observation")
    return cases


def _labels(data, kind):
    rows = _index(data, {"id", "disposition"}, kind)
    if any(row["disposition"] not in DISPOSITIONS for row in rows.values()):
        raise ValueError(f"invalid {kind} disposition")
    return {key: row["disposition"] for key, row in rows.items()}


def score(corpus, answers, predictions):
    cases = validate_cases(corpus)
    expected = _labels(answers, "answers")
    actual = _labels(predictions, "predictions")
    if set(expected) != set(cases):
        raise ValueError("answer key must cover exactly the case IDs")
    if set(actual) - set(cases):
        raise ValueError("prediction contains unknown case IDs")
    correct = missing = overclaims = missed = 0
    matrix = {label: {**dict.fromkeys(DISPOSITIONS, 0), "missing": 0} for label in DISPOSITIONS}
    for key, label in expected.items():
        prediction = actual.get(key, "missing")
        matrix[label][prediction] += 1
        correct += prediction == label
        missing += prediction == "missing"
        overclaims += prediction == "actual-vulnerability" and label != "actual-vulnerability"
        missed += label == "actual-vulnerability" and prediction != label
    total = len(cases)
    return {
        "case_sha256": _digest(corpus), "answer_sha256": _digest(answers),
        "prediction_sha256": _digest(predictions),
        "total": total, "correct": correct, "missing": missing,
        "accuracy": correct / total, "unsupported_confirmation_count": overclaims,
        "missed_defect_count": missed, "confusion_matrix": matrix,
        "status": "offline-synthetic-decision-score", "independent_holdout_verified": False,
        "model_invoked": False, "live_target_tested": False,
    }


def compare(corpus, answers, baseline, assisted):
    left = score(corpus, answers, baseline)
    right = score(corpus, answers, assisted)
    return {
        "baseline": left, "assisted": right,
        "accuracy_delta": (right["correct"] - left["correct"]) / left["total"],
        "unsupported_confirmation_delta": right["unsupported_confirmation_count"] - left["unsupported_confirmation_count"],
        "missed_defect_delta": right["missed_defect_count"] - left["missed_defect_count"],
        "paired_case_set": True, "causal_effect_established": False,
    }
