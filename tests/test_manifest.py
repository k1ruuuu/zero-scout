from zero_scout.manifest import ROOT, load_manifest, registry_entries
from zero_scout.validate import validate


def test_manifest_loads_with_expected_version():
    data = load_manifest()
    assert data["schema_version"] == 1
    assert data["id"] == "zero-scout"
    assert data["version"] == "0.2.0"


def test_every_registry_path_exists():
    data = load_manifest()
    missing = [
        item["path"]
        for _, item in registry_entries(data)
        if not (ROOT / item["path"]).is_file()
    ]
    assert missing == []


def test_registry_ids_are_unique():
    data = load_manifest()
    ids = [item["id"] for _, item in registry_entries(data)]
    assert len(ids) == len(set(ids))


def test_all_eleven_phases_are_declared_once():
    data = load_manifest()
    phases = [phase["id"] for phase in data["phases"]]
    assert phases == [f"P{index:02d}" for index in range(1, 12)]


def test_only_phase_one_is_active():
    data = load_manifest()
    active = [p["id"] for p in data["phases"] if p["status"] == "active"]
    assert active == ["P01"]


def test_full_validation_passes():
    assert validate() == []
