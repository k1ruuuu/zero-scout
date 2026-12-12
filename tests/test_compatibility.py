import yaml

from zero_scout.manifest import ROOT, load_manifest
from zero_scout.validate import read_text, validate


def test_phase_eleven_is_available_and_built():
    data = load_manifest()
    p11 = next(item for item in data["phases"] if item["id"] == "P11")
    assert p11["status"] == "available"
    assert (ROOT / p11["entry"]).is_file()

    graph = yaml.safe_load(read_text("workflows/phase-graph.yaml"))
    g11 = next(item for item in graph["phases"] if item["id"] == "P11")
    assert g11["built"] is True
    assert g11["status"] == "available"
    assert (ROOT / g11["entry"]).is_file()


def test_all_eleven_phases_are_built():
    graph = yaml.safe_load(read_text("workflows/phase-graph.yaml"))
    assert all(phase["built"] is True for phase in graph["phases"])
    assert validate() == []
