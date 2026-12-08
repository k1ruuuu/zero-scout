import re

from zero_scout.manifest import load_manifest
from zero_scout.validate import read_text

REFERENCE = re.compile(r"zs\.ref\.[a-z0-9.-]+")


def test_every_registered_reference_path_exists():
    from zero_scout.manifest import ROOT

    data = load_manifest()
    paths = {row["id"]: row["path"] for row in data["references"]}
    assert len(paths) == len(data["references"])
    for identifier, path in paths.items():
        assert (ROOT / path).is_file(), (identifier, path)


def test_playbook_references_resolve():
    known = {row["id"] for row in load_manifest()["references"]}
    data = load_manifest()
    for row in data["references"]:
        if not row["path"].endswith(".md"):
            continue
        text = read_text(row["path"])
        for identifier in REFERENCE.findall(text):
            if identifier.startswith("zs.ref."):
                assert identifier in known, (row["id"], identifier)


def test_index_lists_every_reference_id():
    index = read_text("references/INDEX.md")
    for row in load_manifest()["references"]:
        assert row["id"] in index
