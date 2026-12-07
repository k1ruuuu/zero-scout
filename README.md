# zero-scout

A universal AI agent security research capability layer. It gives Codex, Claude Code,
OpenCode, Gemini CLI, and other agents the same methodology, validation rules, and output
contract without duplicating logic or replacing their models.

## Structure

| Path | Role |
|---|---|
| `.agents/` | Universal discovery contract, manifest, contracts |
| `skills/` | Canonical methodology and rules (the intelligence) |
| `workflows/` | Phase graph and core operating loop |
| `references/` | On-demand deep knowledge |
| `templates/` | Finding and report templates |
| `.claude/`, `.opencode/`, `.codex/`, `.gemini/` | Thin host adapters |
| `integrations/`, `scripts/` | Optional programmatic execution |
| `docs/` | Architecture, boundaries, usage, contributing |

## Quick start for an agent

Read `AGENTS.md`, then `.agents/manifest.yaml`, then `skills/zero-scout/SKILL.md`. Apply
`zs.rules.authorization` before any active testing.

## Development

```bash
python3 -m pip install -r scripts/requirements.txt
python3 -m pip install pytest
./scripts/checks.sh
```

Using the skill needs no installation. Python and PyYAML are only for the optional
integrity validator.

## Status

All 11 phases (P01-P11) are implemented: core, reconnaissance, enumeration, vulnerability
research, source auditing, validation, optional P07/P08 governance layers (no persistence
techniques, no anti-forensics), bug bounty workflows, report generation, and multi-agent
compatibility (`docs/COMPATIBILITY.md`). See `workflows/phase-graph.yaml`.

## License

The `LICENSE` file is currently empty. Choose a license before distribution.
