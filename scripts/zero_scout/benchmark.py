"""Independent benchmark protocol. Verifies supplied artifacts; never runs a model."""
from __future__ import annotations

from hashlib import sha256
import json

from .schema_tools import load_yaml


def protocol(cases: object, answers: object, predictions: object, *, holdout: float = 0.25) -> dict:
    if not 0 < holdout < 1:
        raise ValueError("holdout must be between zero and one")
    for label, data in (("cases", cases), ("answers", answers), ("predictions", predictions)):
        if not isinstance(data, dict) or type(data.get("schema_version")) is not int or data["schema_version"] != 1:
            raise ValueError(f"{label} requires schema_version 1")
    case_ids = [row.get("id") for row in cases.get("cases", []) if isinstance(row, dict)]
    answer_ids = [row.get("id") for row in answers.get("answers", []) if isinstance(row, dict)]
    prediction_ids = [row.get("id") for row in predictions.get("predictions", []) if isinstance(row, dict)]
    if not case_ids or len(set(case_ids)) != len(case_ids):
        raise ValueError("cases require unique IDs")
    if set(answer_ids) != set(case_ids):
        raise ValueError("answer key must cover every case")
    known = set(case_ids)
    if set(prediction_ids) - known:
        raise ValueError("predictions contain unknown case IDs")
    count = max(1, min(len(case_ids) - 1, round(len(case_ids) * holdout)))
    holdout_ids = sorted(case_ids)[:count]

    def digest(data):
        return sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()

    return {
        "schema_version": 1,
        "case_count": len(case_ids),
        "answer_sha256": digest(answers),
        "prediction_sha256": digest(predictions),
        "case_sha256": digest(cases),
        "holdout_ids_hashed": [sha256(value.encode()).hexdigest() for value in holdout_ids],
        "holdout_count": len(holdout_ids),
        "independent_runner_verified": False,
        "model_invoked": False,
        "holdout_disclosure_verified": False,
        "status": "benchmark-protocol-supplied-artifacts",
    }


def load(path):
    return load_yaml(path)
