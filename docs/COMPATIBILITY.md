# Multi-Agent Compatibility

Zero-Scout keeps all security methodology in `skills/zero-scout/` and exposes it through
thin host adapters. Every supported agent runs the same rules, workflows, and schemas.

## Compatibility matrix

| Host | Adapter entry | Mechanism |
|---|---|---|
| Universal (`AGENTS.md` hosts) | `AGENTS.md`, `.agents/AGENTS.md` | `agents-md` |
| Claude Code | `.claude/CLAUDE.md`, `.claude/skills/zero-scout/SKILL.md` | `native-skill` |
| OpenCode | `.opencode/ADAPTER.md`, `.opencode/adapter.json`, `.opencode/zero-scout.ts` | `config-and-tool` |
| Codex | `.codex/ADAPTER.md`, `.codex/zero-scout.toml` | `config-toml` |
| Gemini CLI | `.gemini/GEMINI.md` | `gemini-md` |

## Adding a new adapter

1. Create a thin pointer under `<host>/` referencing `skills/zero-scout/SKILL.md`,
   `zs.core`, and `zs.rules.authorization`.
2. Keep Markdown adapters under 80 lines and copy zero canonical rule text.
3. Register the adapter in `.agents/manifest.yaml` under `adapters:`.
4. Run `python3 -m zero_scout validate`, `python3 -m zero_scout adapters`, and `pytest`.
