import json

import yaml

from helpers import copy_data, run_cli
from test_enumeration import VALID_SURFACE_MAP
from test_recon import VALID_INVENTORY
from test_reporting import VALID_FINDING
from test_validation_phase import VALID_RECORDS
from test_vuln_research import VALID_CANDIDATES
from zero_scout.graph import build_graph
from zero_scout.manifest import ROOT, load_manifest
from zero_scout.validate import read_text

DOCUMENTS = {
    "assets": copy_data(VALID_INVENTORY),
    "surfaces": copy_data(VALID_SURFACE_MAP),
    "candidates": copy_data(VALID_CANDIDATES),
    "validations": copy_data(VALID_RECORDS),
    "findings": copy_data(VALID_FINDING),
}


def test_graph_links_existing_records():
    result = build_graph(DOCUMENTS)
    types = {node["type"] for node in result["nodes"]}
    assert {"asset", "candidate", "validation"} <= types
    kinds = {edge["kind"] for edge in result["edges"]}
    assert {"exposes", "tested_by"} <= kinds
    assert result["stats"]["nodes"] == len(result["nodes"])


def test_graph_rejects_unknown_collections():
    try:
        build_graph({"unknown": {}})
    except ValueError as exc:
        assert "unknown document types" in str(exc)
    else:
        raise AssertionError("unknown collection was accepted")


def test_graph_is_registered():
    data = load_manifest()
    ids = {row["id"] for row in data["canonical"] + data["references"] + data["contracts"]}
    assert {"zs.ref.graph.attack-surface", "zs.schema.attack-graph"} <= ids
    assert "Node types" in read_text("references/graph/ATTACK-SURFACE-GRAPH.md")


def test_cli_graph(tmp_path):
    source = tmp_path / "bundle.yaml"
    source.write_text(yaml.safe_dump({"documents": DOCUMENTS}), encoding="utf-8")
    result = run_cli("graph", str(source))
    assert result.returncode == 0, result.stderr
    payload = json.loads(result.stdout)
    assert payload["stats"]["nodes"] >= 3
