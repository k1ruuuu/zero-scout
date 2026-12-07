# zero-scout

Zero-Scout is an agent-neutral security research skill framework with optional validation
tooling. It gives compatible coding agents a shared methodology, authorization rules,
workflows, schemas, scope decisions, and evidence/reporting contracts without replacing
their underlying models.

Zero-Scout is not a standalone vulnerability scanner and does not currently ship a fully
autonomous scanning engine. External tool integrations and host-native discovery must be
verified in each supported environment before being described as operational.

## Structure

| Path | Role |
|---|---|
| .agents/ | Universal discovery contract, manifest, and schemas |
| skills/ | Canonical security research methodology and rules |
| workflows/ | Canonical phase graph and workflow definitions |
| references/ | On-demand technical knowledge |
| templates/ | Finding and report templates |
| .claude/, .opencode/, .codex/, .gemini/ | Host-specific pointers and adapter metadata |
| integrations/, scripts/ | Tool contracts and optional validation utilities |
| docs/ | Architecture, boundaries, usage, and compatibility notes |

## Quick start

1. Use the adapter or agent instruction entry supported by your host.
2. Read AGENTS.md, then .agents/manifest.yaml, then skills/zero-scout/SKILL.md.
3. Apply zs.rules.authorization before any active testing.
4. Follow workflows/phase-graph.yaml; optional phases never become implicit authorization.

Discovery behavior differs by agent product and version. See docs/COMPATIBILITY.md and
verify the host-specific smoke test before relying on automatic skill loading.

## Development

```bash
python3 -m pip install -r scripts/requirements.txt
python3 -m pip install pytest
./scripts/checks.sh
```

Using the Markdown skill does not require Python. Python and PyYAML are used by the
optional integrity validator; pytest runs the test suite.

## Implementation status

The repository contains the canonical skill, phase definitions, workflow documents,
security rules, scope snapshot validation, evidence hashing/correlation, attack-surface
graph tooling, evidence-based triage, conservative deduplication, adaptive research planning,
resumable engagement state, cross-record integrity checks, workflow/schema contract validation,
a fail-closed tool invocation policy, versioned schemas, templates, and a Python integrity validator. P07/P08 are optional
governance workflows, not persistence or anti-forensics capabilities. P11 describes host
integration metadata; native discovery and tool execution are not claimed as verified
unless the corresponding host smoke test has passed.

External scanners remain contract-only. An optional local MCP server exposes record validation,
CVSS calculation and report draft preparation only. Consolidated review drafts support Markdown,
JSON, HTML, PDF and DOCX export. See docs/LOCAL-MCP.md, docs/HOST-SMOKE-TEST.md and docs/USAGE.md.

## License

No license has been selected yet. Until a license is added, do not assume this repository
grants permission to redistribute or create derivative works.

## Local source review

Optional Bandit integration reviews explicitly selected local Python source files, returning unreviewed rule metadata. External/live target scanner slots remain contract-only. See docs/USAGE.md.
