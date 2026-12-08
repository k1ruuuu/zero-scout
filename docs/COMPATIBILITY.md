# Multi-Agent Compatibility

Zero-Scout keeps all security methodology in `skills/zero-scout/` and exposes it through
thin host adapters. Repository checks verify pointers and configuration syntax. They do
not prove that an installed host discovers an adapter, loads any rules or workflows, or
enforces authorization. No host is end-to-end verified.

## Compatibility matrix

| Host | Repository entry | What the repository contains |
|---|---|---|
| Universal (`AGENTS.md` hosts) | `AGENTS.md`, `.agents/AGENTS.md` | `agents-md` |
| Claude Code | `.claude/CLAUDE.md`, `.claude/skills/zero-scout/SKILL.md` | Native skill descriptor present; loading unverified |
| OpenCode | `.opencode/ADAPTER.md`, `.opencode/adapter.json`, `.opencode/zero-scout.ts` | Descriptor and an exported TypeScript object; no runtime registration |
| Codex | `.codex/ADAPTER.md`, `.codex/zero-scout.toml` | Root `AGENTS.md` pointer and TOML descriptor; no native skill registration verified |
| Gemini CLI | `.gemini/GEMINI.md` | Instruction file; no packaged extension |

## Adding a new adapter

1. Create a thin pointer under `<host>/` referencing `skills/zero-scout/SKILL.md`,
   `zs.core`, and `zs.rules.authorization`.
2. Keep Markdown adapters under 80 lines and copy zero canonical rule text.
3. Register the adapter in `.agents/manifest.yaml` under `adapters:`.
4. Run `python3 -m zero_scout validate`, `python3 -m zero_scout adapters`, and `pytest`.

To claim runtime compatibility, record the host version, startup and discovery results, canonical skill and authorization rule reads, workflow load, schema conformance, and a refusal case that demonstrates the authorization gate. A CLI version check alone does not establish any of these.
