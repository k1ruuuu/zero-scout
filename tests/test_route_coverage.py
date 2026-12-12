import json

import pytest

from helpers import run_cli
from zero_scout.route_coverage import compare_routes, openapi_routes


GET = {"service": "web.example.test", "method": "GET", "path": "/items/{id}"}


def bundle(registered, reviewed):
    return {
        "schema_version": 1,
        "deployment_ref": "staging-release-42",
        "registered": registered,
        "reviewed": reviewed,
    }


def test_method_template_service_and_context_are_all_required_to_match():
    other_routes = [
        dict(GET, method="POST"),
        dict(GET, path="/items/{id}/"),
        dict(GET, service="other.example.test"),
        dict(GET, context="administrator"),
    ]
    extra = dict(GET, path="/items/123", context="member")
    result = compare_routes(bundle([GET, *other_routes], [GET, GET, extra]))

    assert result["complete"] is False
    assert result["covered_count"] == 1
    assert result["reviewed_count"] == 2
    assert result["reviewed_only"] == [extra]
    assert len(result["missing"]) == 4


@pytest.mark.parametrize(("field", "value"), [
    ("method", "get"),
    ("path", "https://web.example.test/items"),
    ("path", "/items?key=value"),
    ("context", "\n"),
])
def test_invalid_route_records_fail(field, value):
    with pytest.raises(ValueError, match=rf"registered\[0\]\.{field}"):
        compare_routes(bundle([dict(GET, **{field: value})], []))


def test_unavailable_inventory_cannot_report_complete():
    with pytest.raises(ValueError, match="registered must contain"):
        compare_routes(bundle([], []))


@pytest.mark.parametrize(("reviewed", "status"), [([], 1), ([GET], 0)])
def test_cli_coverage_status(tmp_path, reviewed, status):
    path = tmp_path / "routes.yaml"
    path.write_text(json.dumps(bundle([GET], reviewed)), encoding="utf-8")
    result = run_cli("route-coverage", str(path))
    assert result.returncode == status, result.stderr
    payload = json.loads(result.stdout)
    assert payload["complete"] == (status == 0)
    assert payload["deployment_ref"] == "staging-release-42"


def test_cli_adds_local_openapi_operations_to_manual_inventory(tmp_path):
    manual = dict(GET, method="DELETE", context="owner")
    spec = tmp_path / "openapi.json"
    spec.write_text(json.dumps({
        "openapi": "3.1.1",
        "paths": {GET["path"]: {"get": {}, "patch": {}, "parameters": []}},
    }), encoding="utf-8")
    routes = tmp_path / "routes.json"
    routes.write_text(json.dumps(bundle([manual], [GET, manual])), encoding="utf-8")
    result = run_cli("route-coverage", str(routes), "--openapi", GET["service"], str(spec))
    assert result.returncode == 1, result.stderr
    payload = json.loads(result.stdout)
    assert payload["covered_count"] == 2
    assert payload["missing"] == [dict(GET, method="PATCH", context="default")]


@pytest.mark.parametrize(("item", "message"), [
    ({"$ref": "missing.yaml"}, "bundle OpenAPI path item references"),
    ({}, "no documented operations"),
])
def test_openapi_rejects_incomplete_path_items(item, message):
    with pytest.raises(ValueError, match=message):
        openapi_routes({"openapi": "3.0.3", "paths": {"/items": item}}, GET["service"])
