from zero_scout.validate import load_yaml_file, read_text

PLAYBOOK_IDS = [
    "zs.ref.vuln.web", "zs.ref.vuln.network", "zs.ref.vuln.mobile", "zs.ref.vuln.iot",
    "zs.ref.vuln.api", "zs.ref.vuln.auth-session", "zs.ref.vuln.authz-idor",
    "zs.ref.vuln.business-logic", "zs.ref.vuln.cloud", "zs.ref.vuln.crypto",
    "zs.ref.vuln.deserialization", "zs.ref.vuln.nday", "zs.ref.vuln.race",
    "zs.ref.vuln.supply-chain", "zs.ref.vuln.xxe",
]


def test_v02_routes_to_every_playbook():
    workflow = load_yaml_file("workflows/vuln-research.yaml")
    references = next(step for step in workflow["steps"] if step["id"] == "V02")["references"]
    for identifier in PLAYBOOK_IDS:
        assert identifier in references


def test_class_index_mentions_every_playbook():
    index = read_text("references/vuln/CLASS-INDEX.md")
    for identifier in PLAYBOOK_IDS:
        assert identifier in index


def test_class_index_points_to_taxonomy():
    index = read_text("references/vuln/CLASS-INDEX.md")
    assert "zs.ref.taxonomy.registry" in index
    assert "zs.ref.taxonomy.aliases" in index


def test_index_lists_taxonomy_files():
    index = read_text("references/INDEX.md")
    for identifier in ("zs.ref.taxonomy.registry", "zs.ref.taxonomy.aliases", "zs.ref.taxonomy.cwe"):
        assert identifier in index
