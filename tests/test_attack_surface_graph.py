from zero_scout.graph import build_attack_surface_graph, validate_attack_surface_graph


def test_graph_builder_links_assets_surfaces_and_candidates():
    graph = build_attack_surface_graph(
        assets={"assets": [{"id": "A1", "type": "domain", "value": "api.example.test", "source": "program-page", "scope_status": "in-scope"}]},
        surfaces={"surfaces": [{"id": "S1", "asset_id": "A1", "type": "api_route", "value": "/v1/profile", "source": "documentation"}]},
        candidates={"candidates": [{"id": "C1", "surface_id": "S1", "hypothesis": "authorization boundary may be missing"}]},
        generated_at="2026-12-07T12:00:00Z",
    )
    assert validate_attack_surface_graph(graph) == []
    assert {node["id"] for node in graph["nodes"]} == {"asset:A1", "surface:S1", "candidate:C1"}
    assert [edge["relation"] for edge in graph["edges"]] == ["belongs_to", "candidate_for"]


def test_graph_validator_rejects_dangling_edges():
    graph = {
        "graph_id": "broken",
        "generated_at": "2026-12-07T12:00:00Z",
        "nodes": [{"id": "asset:A1", "type": "asset", "label": "a", "scope_status": "in-scope"}],
        "edges": [{"id": "E1", "from": "asset:A1", "to": "surface:MISSING", "relation": "belongs_to"}],
    }
    errors = validate_attack_surface_graph(graph)
    assert any("unresolved to node" in error for error in errors)


def test_graph_validator_checks_evidence_references():
    graph = {
        "graph_id": "evidence",
        "generated_at": "2026-12-07T12:00:00Z",
        "nodes": [{"id": "evidence:E1", "type": "evidence", "label": "E1", "scope_status": "uncertain", "evidence_refs": ["MISSING"]}],
        "edges": [],
    }
    errors = validate_attack_surface_graph(graph, evidence_ids={"E1"})
    assert any("unresolved evidence reference" in error for error in errors)
