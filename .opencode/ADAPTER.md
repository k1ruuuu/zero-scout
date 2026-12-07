# Zero-Scout — OpenCode adapter
Canonical skill ID: `zs.core`.

The native OpenCode Agent Skill is at
`skills/zero-scout/SKILL.md` under `.opencode/skills/zero-scout/SKILL.md`.

## Activation

OpenCode discovers the skill by its directory ID, `zero-scout`. Load it with the native
skill tool or mention `@zero-scout`. The skill points to the canonical methodology at
`skills/zero-scout/SKILL.md`.

Apply `zs.rules.authorization` before active testing, `zs.rules.validation` before
promotion, and `zs.rules.evidence` for proof handling.

## Supplemental files

- `adapter.json` is repository metadata, not a native OpenCode configuration file.
- `zero-scout.ts` is a metadata scaffold, not a registered plugin.
- Native discovery comes from the directory-based skill above.

Do not claim plugin/tool functionality until a real plugin is registered and smoke-tested.
