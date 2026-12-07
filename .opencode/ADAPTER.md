# Zero-Scout — OpenCode adapter

This is a thin pointer. The canonical methodology is
`skills/zero-scout/SKILL.md` (`zs.core`). Do not duplicate it here.

## Activation

Read `.agents/manifest.yaml`, then load `zs.core`. Apply `zs.rules.authorization` before
any active testing. Validate with `zs.rules.validation` and capture with
`zs.rules.evidence`.

## Native mapping

- Discovery: `.agents/AGENTS.md` (universal) + this file.
- Config: `adapter.json`.
- Tool placeholder: `zero-scout.ts` (pointers only, no analysis logic).
- Output: `zs.schema.finding` and `templates/`.

No rules, severity scale, or workflow is defined in this adapter.
