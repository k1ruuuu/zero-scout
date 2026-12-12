"""Compare application-owned route inventories with completed review records."""
from __future__ import annotations

import re

MAX_ROUTES = 10_000
METHOD = re.compile(r"[A-Z][A-Z0-9-]{0,31}")
ROUTE_FIELDS = ("service", "method", "path", "context")
OPENAPI_OPERATIONS = frozenset(("get", "put", "post", "delete", "options", "head", "patch", "trace"))
PATH_ITEM_FIELDS = OPENAPI_OPERATIONS | {"summary", "description", "servers", "parameters"}


def _label(value: object, name: str) -> str:
    if (not isinstance(value, str) or not 1 <= len(value) <= 256
            or not value.isprintable() or value != value.strip()):
        raise ValueError(f"{name} must be a nonempty printable string of at most 256 characters")
    return value


def _routes(rows: object, name: str) -> set[tuple[str, str, str, str]]:
    if not isinstance(rows, list) or len(rows) > MAX_ROUTES:
        raise ValueError(f"{name} must be a list of at most {MAX_ROUTES} routes")

    result = set()
    required = set(ROUTE_FIELDS[:3])
    allowed = set(ROUTE_FIELDS)
    for index, row in enumerate(rows):
        label = f"{name}[{index}]"
        if not isinstance(row, dict) or not required <= row.keys() <= allowed:
            raise ValueError(f"{label} requires service, method, path and optional context")
        service = _label(row["service"], f"{label}.service")
        context = _label(row.get("context", "default"), f"{label}.context")
        method = row["method"]
        if not isinstance(method, str) or not METHOD.fullmatch(method):
            raise ValueError(f"{label}.method must be an uppercase HTTP method")
        path = row["path"]
        if (not isinstance(path, str) or not 1 <= len(path) <= 2048
                or not path.startswith("/") or not path.isprintable()
                or any(char.isspace() or char in "?#" for char in path)):
            raise ValueError(f"{label}.path must be a route template without a query string or fragment")
        result.add((service, method, path, context))
    return result


def openapi_routes(document: object, service: str) -> list[dict[str, str]]:
    """Read inbound HTTP operations from a self-contained OpenAPI 3.0 or 3.1 document."""
    service = _label(service, "OpenAPI service")
    version = document.get("openapi") if isinstance(document, dict) else None
    if not isinstance(version, str) or not re.fullmatch(r"3\.[01]\.\d+", version):
        raise ValueError("route import requires an OpenAPI 3.0 or 3.1 document")
    paths = document.get("paths")
    if not isinstance(paths, dict) or not paths:
        raise ValueError("OpenAPI paths must contain at least one documented path")

    routes = []
    for path, item in paths.items():
        if path.startswith("x-"):
            continue
        if not isinstance(item, dict):
            raise ValueError(f"OpenAPI path item must be a mapping: {path}")
        if "$ref" in item:
            raise ValueError(f"bundle OpenAPI path item references before importing: {path}")
        unknown = {key for key in item if key not in PATH_ITEM_FIELDS and not key.startswith("x-")}
        if unknown:
            raise ValueError(f"unsupported OpenAPI path item fields at {path}: {sorted(unknown)}")
        operations = item.keys() & OPENAPI_OPERATIONS
        if not operations:
            raise ValueError(f"no documented operations for OpenAPI path: {path}")
        for method in sorted(operations):
            if not isinstance(item[method], dict):
                raise ValueError(f"OpenAPI operation must be a mapping: {method.upper()} {path}")
            routes.append({"service": service, "method": method.upper(), "path": path})
    if not routes:
        raise ValueError("OpenAPI paths must contain at least one documented operation")
    return routes


def compare_routes(data: object, *, imported: list[dict[str, str]] | None = None) -> dict:
    """Report gaps against the specified deployment's declared inventory."""
    if (not isinstance(data, dict)
            or set(data) != {"schema_version", "deployment_ref", "registered", "reviewed"}
            or type(data["schema_version"]) is not int or data["schema_version"] != 1):
        raise ValueError("route coverage requires schema_version 1, deployment_ref, registered and reviewed")
    deployment = _label(data["deployment_ref"], "deployment_ref")
    registered = _routes(data["registered"], "registered")
    if imported:
        registered |= _routes(imported, "OpenAPI")
    reviewed = _routes(data["reviewed"], "reviewed")
    if not registered:
        raise ValueError("registered must contain at least one route")

    return {
        "schema_version": 1,
        "deployment_ref": deployment,
        "complete": registered == reviewed,
        "registered_count": len(registered),
        "reviewed_count": len(reviewed),
        "covered_count": len(registered & reviewed),
        "missing": [dict(zip(ROUTE_FIELDS, route)) for route in sorted(registered - reviewed)],
        "reviewed_only": [dict(zip(ROUTE_FIELDS, route)) for route in sorted(reviewed - registered)],
    }
