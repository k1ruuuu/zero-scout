import pytest

from zero_scout.manifest import load_manifest
from zero_scout.validate import frontmatter, read_text

PLAYBOOKS = {
    "zs.ref.vuln.nday": "NDAY-ZERODAY.md",
    "zs.ref.vuln.auth-session": "AUTH-SESSION.md",
    "zs.ref.vuln.authz-idor": "AUTHZ-IDOR.md",
    "zs.ref.vuln.business-logic": "BUSINESS-LOGIC.md",
    "zs.ref.vuln.api": "API-SECURITY.md",
    "zs.ref.vuln.cloud": "CLOUD-INFRA.md",
    "zs.ref.vuln.race": "RACE-CONDITIONS.md",
    "zs.ref.vuln.crypto": "CRYPTOGRAPHY.md",
    "zs.ref.vuln.deserialization": "DESERIALIZATION.md",
    "zs.ref.vuln.supply-chain": "SUPPLY-CHAIN.md",
    "zs.ref.vuln.xxe": "XXE.md",
}


def registered_references():
    return {row["id"]: row["path"] for row in load_manifest()["references"]}


@pytest.mark.parametrize("identifier, filename", PLAYBOOKS.items())
def test_playbook_is_registered_and_canonical(identifier, filename):
    references = registered_references()
    folder = "research" if identifier == "zs.ref.vuln.nday" else "vuln"
    assert references[identifier] == f"references/{folder}/{filename}"
    metadata = frontmatter(references[identifier])
    assert metadata["id"] == identifier
    assert metadata["canonical_source"] is True
    text = read_text(references[identifier])
    assert "Boundary to prove" in text
    assert "Kill criteria" in text
    assert "hypothes" in text.lower() or "not a finding" in text.lower()


def test_index_lists_every_expansion_playbook():
    index = read_text("references/INDEX.md")
    for identifier in PLAYBOOKS:
        assert identifier in index
