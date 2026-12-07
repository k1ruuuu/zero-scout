# Zero-Scout — Codex adapter
Canonical skill ID: `zs.core`.

The native Codex Agent Skill is registered at
`.agents/skills/zero-scout/SKILL.md`. Codex also reads the repository-root AGENTS.md
instruction file. This adapter is supplemental metadata only.

## Activation

Load the native skill ID `zero-scout`, then follow the canonical methodology at
`skills/zero-scout/SKILL.md`. Apply `zs.rules.authorization` before active testing,
`zs.rules.validation` before promotion, and `zs.rules.evidence` for proof handling.

## Supplemental mapping

- Native skill: `.agents/skills/zero-scout/SKILL.md`.
- Repository instructions: `AGENTS.md`.
- Supplemental TOML: `zero-scout.toml`.
- Canonical output: `zs.schema.finding`.

TOML metadata is not a native Codex skill-registration mechanism. Do not treat this file
as proof that the skill has loaded; verify it with Codex's skill listing or invocation.
