# Zero-Scout — Codex adapter

This is a thin pointer. The canonical methodology is
`skills/zero-scout/SKILL.md` (`zs.core`). Do not duplicate it here.

## Activation

Codex discovers `.agents/AGENTS.md` at the repository root. Read `.agents/manifest.yaml`,
then load `zs.core`. Apply `zs.rules.authorization` before any active testing. Validate
with `zs.rules.validation` and capture with `zs.rules.evidence`.

## Native mapping

- Discovery: repository `AGENTS.md` convention + this file.
- TOML mapping: `zero-scout.toml`.
- Workflows: `workflows/core-loop.yaml`, `workflows/phase-graph.yaml`.
- Output: `zs.schema.finding` via `templates/finding.md`.

No rules, severity scale, or workflow is defined in this adapter.
