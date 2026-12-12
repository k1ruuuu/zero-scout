"""Keep the README counts in sync with the project's registries."""

import argparse
import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def read_yaml(path):
    return yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))


def read_json(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def metrics_sections():
    taxonomy = "references/taxonomy/CLASS-REGISTRY.yaml"
    coverage = "references/standards/COVERAGE-MATRIX.yaml"
    provenance = "references/standards/CASE-PROVENANCE.json"
    phase_graph = "workflows/phase-graph.yaml"
    tools = "tools/catalog.json"

    class_ids = {row["id"] for row in read_yaml(taxonomy)["registry"]}
    core_classes = class_ids - {"CL-NDAY", "CL-UNCLASSIFIED"}
    reference_ids = {row["id"] for row in read_yaml("manifest.yaml")["references"]}
    rows = read_yaml(coverage)["coverage"]
    playbooks = {row["playbook"] for row in rows}
    if missing := playbooks - reference_ids:
        raise ValueError(f"Unregistered playbooks: {', '.join(sorted(missing))}")
    advance_playbooks = {row["playbook"] for row in rows if row["depth_target"] == 4}
    cases = {row["record"] for row in read_json(provenance)["cases"]}
    phases = {row["id"] for row in read_yaml(phase_graph)["phases"]}
    tool_ids = {row["id"] for row in read_json(tools)["tools"]}

    summary = (
        "> An agent-agnostic toolkit for authorized security reviews"
        f" · **{len(playbooks)} knowledge-base playbooks**"
        f" · **{len(core_classes)} core vulnerability classes**"
        f" · **{len(cases)} distinct public records cited**"
        f" · **{len(phases)} review phases**"
        f" · **{len(tool_ids)} cataloged tools**"
        " · local code review, evidence triage, and Markdown report drafting."
    )
    table = "\n".join((
        "| Metric | Count | Source |",
        "| --- | ---: | --- |",
        f"| Core vulnerability classes | **{len(core_classes)}** | [Class registry]({taxonomy}) |",
        f"| Registered knowledge-base playbooks | **{len(playbooks)}** | [Coverage matrix]({coverage}) · [Reference registry](manifest.yaml) |",
        f"| Playbooks with an Advance depth target | **{len(advance_playbooks)}** | [Playbook standard](references/standards/PLAYBOOK-STANDARD.md) |",
        f"| Distinct public records cited in the case index | **{len(cases)}** | [Case provenance]({provenance}) |",
        f"| Review phases | **{len(phases)}** | [Phase graph]({phase_graph}) |",
        f"| Tool catalog entries | **{len(tool_ids)}** | [Tool catalog]({tools}) |",
    ))
    return {"project-summary": summary, "project-metrics": table}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    readme = ROOT / "README.md"
    existing = readme.read_text(encoding="utf-8")
    try:
        sections = metrics_sections()
    except ValueError as exc:
        parser.error(str(exc))

    updated = existing
    for name, section in sections.items():
        start = f"<!-- {name}:start -->"
        end = f"<!-- {name}:end -->"
        marker = re.compile(rf"^{start}\n.*?^{end}$", re.MULTILINE | re.DOTALL)
        if len(marker.findall(updated)) != 1:
            parser.error(f"Expected exactly one {name} block in README.md")
        updated = marker.sub(lambda _: f"{start}\n\n{section}\n\n{end}", updated)
    if updated == existing:
        return 0
    if args.check:
        parser.exit(1, "README metrics differ from the registries. Run python3 scripts/update_readme_metrics.py.\n")
    readme.write_text(updated, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
