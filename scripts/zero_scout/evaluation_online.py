"""Online evidence-review prediction through an operator-configured AI endpoint."""
from __future__ import annotations

import json
import os

from .evaluation import score
from .online import fetch, post_json
from .review import DISPOSITIONS


def predict(cases: dict, *, endpoint: str, model: str, api_key_env: str | None = None) -> dict:
    rows = cases.get("cases")
    if not isinstance(rows, list) or not rows:
        raise ValueError("cases must contain a nonempty list")
    prompt = {
        "task": "Classify each case disposition from its policy and observation.",
        "allowed_dispositions": list(DISPOSITIONS),
        "cases": [{"id": row.get("id"), "policy": row.get("policy"),
                   "observation": row.get("observation")} for row in rows],
        "output": "Return only a JSON array of {id, disposition}.",
    }
    headers = {}
    if api_key_env:
        key = os.environ.get(api_key_env)
        if not key:
            raise ValueError(f"missing API key in environment {api_key_env}")
        headers["Authorization"] = f"Bearer {key}"
    response = post_json(endpoint, {"model": model, "messages": [
        {"role": "user", "content": json.dumps(prompt)}], "temperature": 0}, headers=headers)
    content = response.get("choices", [{}])[0].get("message", {}).get("content")
    if isinstance(content, str):
        parsed = json.loads(content)
    else:
        parsed = content
    if not isinstance(parsed, list):
        raise ValueError("model output must be a JSON array")
    seen = set()
    for row in parsed:
        if not isinstance(row, dict) or row.get("disposition") not in DISPOSITIONS:
            raise ValueError("invalid model disposition")
        identifier = row.get("id")
        if identifier in seen:
            raise ValueError("duplicate model prediction")
        seen.add(identifier)
    return {"schema_version": 1, "predictions": parsed}


def run(corpus: dict, answers: dict, *, endpoint: str, model: str, api_key_env: str | None = None) -> dict:
    predictions = predict(corpus, endpoint=endpoint, model=model, api_key_env=api_key_env)
    result = score(corpus, answers, predictions)
    return {"predictions": predictions, "score": result, "online_prediction": True}


def load_cases(path_or_url: str) -> dict:
    if path_or_url.startswith(("http://", "https://")):
        return fetch(path_or_url)
    with open(path_or_url, encoding="utf-8") as handle:
        return json.load(handle)
