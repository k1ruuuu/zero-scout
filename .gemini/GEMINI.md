# Zero-Scout — Gemini CLI adapter

This is a thin pointer. The canonical methodology is
`skills/zero-scout/SKILL.md` (`zs.core`). Do not duplicate it here.

## Activation

Read `.agents/manifest.yaml`, then load `zs.core`. Apply `zs.rules.authorization` before
any active testing. Use `zs.rules.validation` before reporting and `zs.rules.evidence`
while collecting proof.

## Native mapping

- Discovery: `.agents/AGENTS.md` (universal) + this file.
- Universal contract: `.agents/AGENTS.md`.
- Workflows: `workflows/core-loop.yaml`, `workflows/phase-graph.yaml`.
- Output: `zs.schema.finding` via `templates/finding.md`.

No rules, severity scale, or workflow is defined in this adapter.
