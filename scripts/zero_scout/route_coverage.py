"""Compare application-owned route inventories with completed review records."""
from __future__ import annotations

import re

MAX_ROUTES = 10_000
MAX_IMPORTS = 32
METHOD = re.compile(r"[A-Z][A-Z0-9-]{0,31}")
ROUTE_FIELDS = ("service", "method", "path", "context")
OPENAPI_OPERATIONS = frozenset(("get", "put", "post", "delete", "options", "head", "patch", "trace"))
PATH_ITEM_FIELDS = OPENAPI_OPERATIONS | {"summary", "description", "servers", "parameters"}


def _label(value: object, name: str) -> str:
    if (not isinstance(value, str) or not 1 <= len(value) <= 256
            or not value.isprintable() or value != value.strip()):
        raise ValueError(f"{name} must be a nonempty printable string of at most 256 characters")
    return value


def _route_path(value: object, name: str) -> str:
    if (not isinstance(value, str) or not 1 <= len(value) <= 2048
            or not value.startswith("/") or not value.isprintable()
            or any(char.isspace() or char in "?#" for char in value)):
        raise ValueError(f"{name} must be a route template without a query string or fragment")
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
        path = _route_path(row["path"], f"{label}.path")
        result.add((service, method, path, context))
    return result


def openapi_routes(document: object, service: str, *, prefix: str = "/") -> list[dict[str, str]]:
    """Read inbound HTTP operations from a self-contained OpenAPI 3.0 or 3.1 document."""
    service = _label(service, "OpenAPI service")
    prefix = _route_path(prefix, "OpenAPI mount prefix")
    if prefix != "/" and (prefix.endswith("/") or "//" in prefix
                          or any(part in (".", "..") for part in prefix.split("/"))
                          or any(char in prefix for char in "{}\\")):
        raise ValueError("OpenAPI mount prefix must be a literal absolute path without a trailing slash")
    version = document.get("openapi") if isinstance(document, dict) else None
    if not isinstance(version, str) or not re.fullmatch(r"3\.[01]\.\d+", version):
        raise ValueError("route import requires an OpenAPI 3.0 or 3.1 document")
    paths = document.get("paths")
    if not isinstance(paths, dict) or not paths:
        raise ValueError("OpenAPI paths must contain at least one documented path")

    routes = []
    for path, item in paths.items():
        if isinstance(path, str) and path.startswith("x-"):
            continue
        path = _route_path(path, "OpenAPI path")
        mounted = _route_path(prefix.rstrip("/") + path, "mounted OpenAPI path")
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
            routes.append({"service": service, "method": method.upper(), "path": mounted})
            if len(routes) > MAX_ROUTES:
                raise ValueError(f"OpenAPI file must contain at most {MAX_ROUTES} operations")
    if not routes:
        raise ValueError("OpenAPI paths must contain at least one documented operation")
    return routes


def _snapshot(data: object, label: str) -> tuple[str, set, set]:
    if (not isinstance(data, dict)
            or set(data) != {"schema_version", "deployment_ref", "registered", "reviewed"}
            or type(data["schema_version"]) is not int or data["schema_version"] != 1):
        raise ValueError(f"{label} requires schema_version 1, deployment_ref, registered and reviewed")
    field_prefix = "" if label == "route coverage" else f"{label}."
    return (
        _label(data["deployment_ref"], f"{field_prefix}deployment_ref"),
        _routes(data["registered"], f"{field_prefix}registered"),
        _routes(data["reviewed"], f"{field_prefix}reviewed"),
    )


def compare_routes(
    data: object,
    *,
    imported: list[dict[str, str]] | None = None,
    inventories: tuple[object, ...] = (),
) -> dict:
    """Report gaps against the specified deployment's declared inventory."""
    deployment, registered, reviewed = _snapshot(data, "route coverage")
    if imported is not None:
        registered |= _routes(imported, "OpenAPI")
    for index, inventory in enumerate(inventories):
        label = f"inventory[{index}]"
        other_deployment, other_registered, other_reviewed = _snapshot(inventory, label)
        if other_deployment != deployment:
            raise ValueError(f"{label}.deployment_ref must match the primary inventory")
        registered |= other_registered
        reviewed |= other_reviewed
    if max(len(registered), len(reviewed)) > MAX_ROUTES:
        raise ValueError(f"combined inventory must contain at most {MAX_ROUTES} distinct routes per list")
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
