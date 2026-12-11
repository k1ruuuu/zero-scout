# zero-scout

A repository of security review methodology, workflow definitions, schemas, and offline
validation tools. Native host compatibility is not yet verified.

## Structure

| Path | Role |
|---|---|
| `.agents/` | Universal discovery contract, manifest, contracts |
| `skills/` | Canonical methodology and rules (the intelligence) |
| `workflows/` | Phase graph and core operating loop |
| `references/` | On-demand deep knowledge |
| `templates/` | Finding and report templates |
| `.claude/`, `.opencode/`, `.codex/`, `.gemini/` | Thin host adapters |
| `integrations/`, `scripts/` | External tool contracts and the offline review CLI |
| `tools/` | Descriptive third-party tool catalog (no executable integration) |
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

Using the skill needs no installation. Python and PyYAML support the integrity validator
and [offline review CLI](docs/OFFLINE-REVIEW.md), including scope checks, evidence
correlation, and resumable local checkpoints.

## Local tool inventory

See [Tool Engine foundation](docs/TOOL-ENGINE.md) for the 20-category catalog and local,
non-executing inventory interface, environment observations and operator-supplied software
assurance records. No automatic installation or target scanning is provided.

## Status

All 11 phase definitions (P01–P11) are registered. The canonical skill, rules, workflow
YAML, schema validators, and Markdown report renderer are available. The phase graph is
checked as static metadata. No autonomous scanning engine or external tool integration
is available: the ten entries in `integrations/tools.yaml` are `contract-only`.
[Host adapters](docs/COMPATIBILITY.md) have repository checks but no end-to-end host
verification.

## License

No license file is included. Choose and add a license before distribution.

## Offline evaluation

See [evidence decision evaluation](docs/EVALUATION.md) for synthetic review cases and
paired scoring of supplied decisions. No model or live-target benchmark is claimed.
