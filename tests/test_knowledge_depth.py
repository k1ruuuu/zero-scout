import re

import pytest

from zero_scout.manifest import load_manifest
from zero_scout.validate import read_text

SECTIONS = [
    "Overview", "Security Model", "Technical Background", "Classification", "Root Cause",
    "Preconditions", "Security Controls", "Evidence Requirements", "False Positive",
    "False Negative", "Impact Analysis", "Lab Case Studies", "Remediation",
    "Regression Testing", "References",
]
PLAYBOOKS = [
    "zs.ref.vuln.web", "zs.ref.vuln.network", "zs.ref.vuln.mobile", "zs.ref.vuln.iot",
    "zs.ref.vuln.api", "zs.ref.vuln.auth-session", "zs.ref.vuln.authz-idor",
    "zs.ref.vuln.business-logic", "zs.ref.vuln.cloud", "zs.ref.vuln.crypto",
    "zs.ref.vuln.deserialization", "zs.ref.vuln.nday", "zs.ref.vuln.race",
    "zs.ref.vuln.supply-chain", "zs.ref.vuln.xxe",
]


def playbook_text(identifier):
    path = next(row["path"] for row in load_manifest()["references"] if row["id"] == identifier)
    return read_text(path)


@pytest.mark.parametrize("identifier", PLAYBOOKS)
def test_playbook_has_all_fifteen_sections_in_order(identifier):
    text = playbook_text(identifier)
    positions = [text.find(f"## {section}") for section in SECTIONS]
    assert all(position >= 0 for position in positions), identifier
    assert positions == sorted(positions), identifier


@pytest.mark.parametrize("identifier", PLAYBOOKS)
def test_playbook_is_substantive(identifier):
    text = playbook_text(identifier)
    assert len(text.splitlines()) >= 60, identifier
    assert "P04 is read-only" in text and "P06" in text
    assert "False Positive" in text and "False Negative" in text


def test_standard_declares_the_same_sections():
    standard = read_text("references/standards/PLAYBOOK-STANDARD.md")
    for section in SECTIONS:
        assert section in standard
