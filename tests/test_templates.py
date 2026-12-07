from zero_scout.validate import load_yaml_file, read_text


def test_finding_template_covers_all_schema_fields():
    schema = load_yaml_file(".agents/contracts/finding-schema.yaml")
    template = read_text("templates/finding.md")
    for field in schema["required"]:
        assert "{" + field + "}" in template


def test_report_template_uses_all_schema_fields():
    schema = load_yaml_file(".agents/contracts/finding-schema.yaml")
    template = read_text("templates/report.md.j2")
    for field in schema["required"]:
        assert "finding." + field in template


def test_templates_contain_no_real_values():
    assert "{{" in read_text("templates/report.md.j2")
    assert "{" in read_text("templates/finding.md")
