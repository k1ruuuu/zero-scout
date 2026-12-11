"""Online-capable dependency resolution from owner-supplied declarations."""
from __future__ import annotations

from collections import defaultdict

from .schema_tools import load_yaml


def resolve(data: object) -> dict:
    if (not isinstance(data, dict) or set(data) != {"schema_version", "nodes"}
            or type(data["schema_version"]) is not int or data["schema_version"] != 1):
        raise ValueError("dependency envelope requires schema_version 1 and nodes")
    nodes = data["nodes"]
    if not isinstance(nodes, list) or not nodes:
        raise ValueError("nodes must be a nonempty list")
    graph: dict[str, list[str]] = {}
    for index, row in enumerate(nodes):
        if not isinstance(row, dict):
            raise ValueError(f"nodes[{index}] must be a mapping")
        identifier = row.get("id")
        deps = row.get("dependencies", [])
        if not isinstance(identifier, str) or not identifier.strip() or identifier in graph:
            raise ValueError(f"nodes[{index}]: invalid or duplicate id")
        if not isinstance(deps, list) or any(not isinstance(dep, str) or not dep.strip() for dep in deps):
            raise ValueError(f"nodes[{index}]: invalid dependencies")
        graph[identifier] = deps

    missing = {dep for deps in graph.values() for dep in deps if dep not in graph}
    errors = [f"unknown dependency '{dep}'" for dep in sorted(missing)]

    visiting: set[str] = set()
    done: set[str] = set()
    cycles: list[str] = []

    def visit(identifier: str, stack: tuple[str, ...]) -> None:
        if identifier in visiting:
            cycles.append(" -> ".join(stack + (identifier,)))
            return
        if identifier in done:
            return
        visiting.add(identifier)
        for dep in graph.get(identifier, []):
            if dep in graph:
                visit(dep, stack + (identifier,))
        visiting.discard(identifier)
        done.add(identifier)

    for identifier in sorted(graph):
        visit(identifier, ())

    order: list[str] = []
    emitted: set[str] = set()
    for identifier in sorted(graph):
        for dep in graph[identifier]:
            if dep in graph and dep not in emitted:
                emitted.add(dep)
                order.append(dep)
        if identifier not in emitted:
            emitted.add(identifier)
            order.append(identifier)

    return {
        "schema_version": 1,
        "order": order,
        "unknown_dependencies": sorted(missing),
        "cycles": cycles,
        "status": "resolved" if not errors and not cycles else "unresolved",
        "execution": False,
        "authorization_granted": False,
    }


def load(path):
    return load_yaml(path)
