from zero_scout.manifest import load_manifest
from zero_scout.validate import load_yaml_file


def test_coverage_matrix_references_registered_playbooks_and_sources():
    manifest = load_manifest()
    playbooks = {row["id"] for row in manifest["references"]}
    sources = {row["id"] for row in load_yaml_file("references/standards/SOURCES.yaml")["sources"]}
    matrix = load_yaml_file("references/standards/COVERAGE-MATRIX.yaml")["coverage"]
    assert len(matrix) == 145
    assert len({row['playbook'] for row in matrix}) == len(matrix)
    for row in matrix:
        assert row["playbook"] in playbooks
        assert set(row["standards"]) <= sources
        assert isinstance(row["depth_target"], int) and 1 <= row["depth_target"] <= 5


def test_depth_targets_are_not_claimed_as_current_depth():
    matrix = load_yaml_file("references/standards/COVERAGE-MATRIX.yaml")
    notes = " ".join(matrix["notes"])
    assert "planning target" in notes
