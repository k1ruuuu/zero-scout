"""Dry-run phase planning. It resolves declared transitions only; nothing executes."""
from __future__ import annotations

from collections import deque

from .validate import load_yaml_file


def _text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def build_plan(request: object, graph: dict | None = None) -> dict:
    graph = graph or load_yaml_file("workflows/phase-graph.yaml")
    if (not isinstance(request, dict) or set(request) != {"schema_version", "authorization_ref", "start", "end"}
            or type(request["schema_version"]) is not int or request["schema_version"] != 1):
        raise ValueError("plan request requires schema_version 1, authorization_ref, start and end")
    if not _text(request["authorization_ref"]) or not _text(request["start"]) or not _text(request["end"]):
        raise ValueError("authorization_ref, start and end must be nonempty strings")

    phases = graph.get("phases")
    transitions = graph.get("transitions")
    if not isinstance(phases, list) or not isinstance(transitions, list):
        raise ValueError("phase graph is incomplete")
    known = {row.get("id") for row in phases if isinstance(row, dict)}
    start, end = request["start"], request["end"]
    if start not in known or end not in known:
        raise ValueError("plan start or end is not a registered phase")

    edges: dict[str, list[dict]] = {}
    for row in transitions:
        if not isinstance(row, dict) or row.get("from") not in known or row.get("to") not in known:
            continue
        edges.setdefault(row["from"], []).append(row)

    queue = deque([(start, [])])
    visited = {start}
    found = None
    while queue:
        phase, path = queue.popleft()
        if phase == end:
            found = path
            break
        for row in edges.get(phase, []):
            target = row["to"]
            if target in visited:
                continue
            visited.add(target)
            queue.append((target, path + [row]))

    if found is None:
        raise ValueError("no registered transition path from start to end")

    augmented: list[dict] = []
    for index, step in enumerate(found):
        via = step.get("via")
        if via and index:
            ancestor = found[index - 2]["to"] if index >= 2 else start
            for candidate in transitions:
                if (not isinstance(candidate, dict)
                        or candidate.get("via") != via
                        or candidate.get("to") != step["to"]
                        or candidate.get("from") == step["from"]):
                    continue
                feeder = next((row for row in edges.get(ancestor, [])
                               if row.get("to") == candidate["from"]), None)
                if feeder is not None and feeder not in augmented:
                    augmented.append(feeder)
                if candidate not in augmented:
                    augmented.append(candidate)
        if step not in augmented:
            augmented.append(step)

    return {
        "schema_version": 1,
        "authorization_ref": request["authorization_ref"],
        "start": start,
        "end": end,
        "path": [
            {"from": step["from"], "to": step["to"],
             "via": step.get("via"), "condition": step.get("condition")}
             for step in augmented

        ],
        "execution": False,
        "tools_invoked": [],
        "targets_contacted": [],
        "authorization_granted": False,
        "status": "dry-run-plan",
    }
