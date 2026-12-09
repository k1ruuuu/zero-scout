"""Offline metadata constraints and reference integrity, not a model benchmark."""
from copy import deepcopy

import pytest

from test_vuln_research import VALID_CANDIDATES
from zero_scout.candidates import validate_candidates
from zero_scout.manifest import load_manifest
from zero_scout.validate import frontmatter, read_text, load_yaml_file

UNRESOLVED = (
    "blocked-by-control", "suspected-filtering", "inconclusive",
    "not-reachable", "authorization-required", "local-policy-violation",
)
RESOLVED = ("expected-behavior", "false-positive")


def fixture(outcome, status):
    data = deepcopy(VALID_CANDIDATES)
    row = data["candidates"][0]
    row.update(status=status, control_observation=outcome,
               control_evidence_ref="synthetic-review-record",
               notes="Synthetic owner policy record",
               validation_ref="synthetic-validation")
    return data


@pytest.mark.parametrize("outcome", UNRESOLVED + RESOLVED)
def test_control_observation_can_be_recorded_as_hypothesis(outcome):
    assert validate_candidates(fixture(outcome, "hypothesis")) == []


@pytest.mark.parametrize("outcome", UNRESOLVED + RESOLVED)
@pytest.mark.parametrize("status", ["observed", "promoted"])
def test_control_metadata_cannot_promote_a_candidate(outcome, status):
    assert any("control_observation cannot support" in e
               for e in validate_candidates(fixture(outcome, status)))


@pytest.mark.parametrize("outcome", UNRESOLVED)
def test_unresolved_or_local_only_outcome_cannot_kill_candidate(outcome):
    assert any("control_observation cannot support" in e
               for e in validate_candidates(fixture(outcome, "killed")))


@pytest.mark.parametrize("outcome", RESOLVED)
def test_resolved_expected_or_false_positive_requires_normal_kill_reason(outcome):
    data = fixture(outcome, "killed")
    assert validate_candidates(data) == []
    data["candidates"][0].pop("notes")
    assert validate_candidates(data)


@pytest.mark.parametrize("value", ["", None, [], 12])
def test_control_evidence_reference_must_be_nonempty_text(value):
    data = fixture("blocked-by-control", "hypothesis")
    data["candidates"][0]["control_evidence_ref"] = value
    assert any("control_evidence_ref" in e for e in validate_candidates(data))


def test_missing_evidence_reference_rejected():
    data = fixture("inconclusive", "hypothesis")
    data["candidates"][0].pop("control_evidence_ref")
    assert validate_candidates(data)


def test_orphan_reference_rejected():
    data = fixture("inconclusive", "hypothesis")
    data["candidates"][0].pop("control_observation")
    assert validate_candidates(data)


@pytest.mark.parametrize("outcome", ["confirmed", "safe", None, []])
def test_unsupported_control_outcome_rejected(outcome):
    assert validate_candidates(fixture(outcome, "hypothesis"))


def test_legacy_candidate_remains_compatible():
    assert validate_candidates(deepcopy(VALID_CANDIDATES)) == []


def test_assurance_reference_registry_and_phase_pointers():
    rows = {row["id"]: row["path"] for row in load_manifest()["references"]}
    keys = {"index", "waf", "interpretation", "evidence", "platform", "lifecycle", "cases"}
    assert {k for k in rows if k.startswith("zs.ref.controls.")} == {
        "zs.ref.controls." + k for k in keys}
    for key in keys:
        identifier = "zs.ref.controls." + key
        assert frontmatter(rows[identifier])["id"] == identifier
        assert identifier in read_text("references/INDEX.md")
    for phase in ("P04-vuln-research", "P05-source-audit", "P06-exploit-validation"):
        assert "zs.ref.controls." in read_text("skills/zero-scout/phases/" + phase + ".md")
    for entry in load_yaml_file("references/standards/COVERAGE-MATRIX.yaml")["coverage"]:
        assert "zs.ref.controls.evidence" in read_text(rows[entry["playbook"]])


def test_identical_response_is_not_an_automatic_kill():
    for path in ("references/research/ADAPTIVE-STRATEGY.md",
                 "skills/zero-scout/rules/ADAPTIVE-STRATEGY.md",
                 "skills/zero-scout/rules/HYPOTHESIS-DISCIPLINE.md"):
        body = read_text(path)
        assert "inconclusive" in body
        assert "stop" in body.lower()
        assert "kill the hypothesis rather than reinterpreting it" not in body.lower()
