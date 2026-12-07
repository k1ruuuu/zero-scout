from __future__ import annotations

import math


def score_vector(vector: str) -> dict:
    """Calculate a supplied CVSS vector; do not infer metric values from findings."""
    from cvss import CVSS3, CVSS4
    if not isinstance(vector, str):
        raise ValueError("CVSS vector must be a string")
    if vector.startswith("CVSS:3.1/"):
        engine = CVSS3
        version = "3.1"
    elif vector.startswith("CVSS:4.0/"):
        engine = CVSS4
        version = "4.0"
    else:
        raise ValueError("supported vector versions are 3.1 and 4.0")
    try:
        score = float(engine(vector).scores()[0])
    except Exception as exc:
        raise ValueError("invalid CVSS vector") from exc
    if not math.isfinite(score) or not 0 <= score <= 10:
        raise ValueError("invalid computed score")
    severity = ("critical" if score >= 9 else "high" if score >= 7 else
                "medium" if score >= 4 else "low" if score > 0 else "none")
    return {"version": version, "vector": vector, "score": score, "severity": severity}
