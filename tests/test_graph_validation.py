import pytest

from helpers import copy_data
from test_attack_graph import DOCUMENTS
from zero_scout.graph import build_graph, validate_graph
from zero_scout.validate import read_text


def test_dangling_edge_is_rejected():
    documents = copy_data(DOCUMENTS)
    documents["surfaces"]["surfaces"][0]["asset_id"] = "missing"
    errors = validate_graph(documents)
    assert any("unknown source" in error for error in errors)
    with pytest.raises(ValueError, match="unknown source"):
        build_graph(documents)


def test_duplicate_id_is_rejected():
    documents = copy_data(DOCUMENTS)
    documents["surfaces"]["surfaces"].append(dict(documents["surfaces"]["surfaces"][0]))
    errors = validate_graph(documents)
    assert any("duplicate id" in error for error in errors)


def test_ambiguous_id_across_collections_is_rejected():
    documents = copy_data(DOCUMENTS)
    documents["findings"]["id"] = "S001"
    errors = validate_graph(documents)
    assert any("ambiguous across types" in error for error in errors)


def test_invalid_collection_record_is_rejected():
    documents = copy_data(DOCUMENTS)
    documents["assets"]["assets"][0]["scope_status"] = "invalid"
    errors = validate_graph(documents)
    assert any("scope_status" in error for error in errors)


def test_reference_documents_mention_validation():
    text = read_text("references/graph/ATTACK-SURFACE-GRAPH.md")
    assert "does not prove reachability" in text


def test_existing_wrong_type_is_rejected():
    documents = copy_data(DOCUMENTS)
    candidate = documents["candidates"]["candidates"][0]
    documents["surfaces"]["surfaces"][0]["asset_id"] = candidate["id"]
    errors = validate_graph(documents)
    assert any("invalid source type" in error for error in errors)
