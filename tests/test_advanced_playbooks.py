"""Structural acceptance checks, not a measure of technical truth."""
import re

import pytest

from zero_scout.manifest import load_manifest
from zero_scout.validate import load_yaml_file, read_text

SECTIONS = (
    "Overview", "Security Model", "Technical Background", "Classification",
    "Root Cause", "Preconditions", "Security Controls", "Evidence Requirements",
    "False Positive", "False Negative", "Impact Analysis", "Lab Case Studies",
    "Remediation", "Regression Testing", "References",
)
COVERAGE = load_yaml_file("references/standards/COVERAGE-MATRIX.yaml")["coverage"]


@pytest.mark.parametrize("entry", COVERAGE, ids=[row["playbook"] for row in COVERAGE])
def test_advanced_content_has_control_matrix_and_specific_context(entry):
    paths = {row["id"]: row["path"] for row in load_manifest()["references"]}
    text = read_text(paths[entry["playbook"]])
    headings = re.findall(r"^## ([^\n]+)$", text, re.MULTILINE)
    expected = list(SECTIONS)
    if entry['playbook'].startswith(('zs.ref.vuln.cwe.', 'zs.ref.vuln.deep.')):
        expected[expected.index('Lab Case Studies')] = 'Real-world Case Studies'
    assert headings == expected
    sections = dict(zip(headings, re.split(r"^## [^\n]+\n", text, flags=re.MULTILINE)[1:]))
    assert len(sections["Technical Background"].split()) >= 150
    rows = [line for line in sections["Security Controls"].splitlines()
            if line.startswith("| ") and not line.startswith("|---")]
    assert len(rows) >= 5
    assert "P04 is read-only" in sections["Preconditions"]
    assert "P06" in sections["Preconditions"]
    assert "https://" in text
    assert entry["depth_target"] == 4


def test_advanced_target_covers_every_registered_playbook():
    registered = {r["id"] for r in load_manifest()["references"]
                  if r["id"].startswith("zs.ref.vuln.") and r["id"] != "zs.ref.vuln.index"}
    assert {row["playbook"] for row in COVERAGE} == registered
    assert len(COVERAGE) == len(registered)
