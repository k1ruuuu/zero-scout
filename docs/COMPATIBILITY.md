# Multi-Agent Compatibility

Zero-Scout keeps all security methodology in `skills/zero-scout/` and exposes it through
thin host adapters. Two evidence levels are distinguished:

- **L0 — repository contract** (verified by `pytest`): the host has a discovery entry, that
  entry points to the canonical skill, authorization rule, registered workflows, and output
  schema, and contains no authorization bypass instruction.
- **L1 — live host smoke** (opt-in): an installed host is actually invoked with a prompt and
  must print the canonical skill ID and path. Enable with `ZS_HOST_LIVE_TESTS=1` and provide
  `ZS_HOST_<HOST>_CMD` (and optionally `ZS_HOST_<HOST>_AUTH_CMD`) as a non-interactive
  command template.

L0 does **not** prove that an installed host discovers, loads, or enforces anything. L1 is
skipped by default. A full workflow run (L2) is not claimed.

Native listing probes are additionally available with `ZS_HOST_NATIVE_TESTS=1`. On the
development machine these were executed: `opencode agent list` reported
`zero-scout (primary)`, and `gemini skills list --all` reported `zero-scout [Enabled]` after
linking the repository skill. These prove repository discovery only, not that a model
followed the authorization gate.

## Compatibility matrix

| Host | Repository entry | What the repository contains |
|---|---|---|
| Universal (`AGENTS.md` hosts) | `AGENTS.md`, `.agents/AGENTS.md` | `agents-md` |
| Claude Code | `.claude/CLAUDE.md`, `.claude/skills/zero-scout/SKILL.md` | Native skill descriptor present; loading unverified |
| OpenCode | `.opencode/ADAPTER.md`, `adapter.json`, `zero-scout.ts`, `.opencode/agents/zero-scout.md`, `.opencode/plugins/zero-scout.ts`, `opencode.json` | Native agent descriptor and plugin registration contract |
| Codex | `.codex/ADAPTER.md`, `zero-scout.toml`, `.codex/skills/zero-scout/SKILL.md`, root `AGENTS.md` | Native skill descriptor; loading unverified |
| Gemini CLI | `.gemini/GEMINI.md`, `.gemini/skills/zero-scout/SKILL.md` | Native skill descriptor; `skills link` required |

## Evidence levels per host

| Host | Repository entry | L0 | L1 |
|---|---|---|---|
| Universal | `AGENTS.md`, `.agents/AGENTS.md` | verified by tests | not claimed |
| Claude Code | `.claude/CLAUDE.md`, `.claude/skills/zero-scout/SKILL.md` | verified by tests | opt-in |
| Codex | `.codex/ADAPTER.md`, `zero-scout.toml`, `.codex/skills/zero-scout/SKILL.md`, root `AGENTS.md` | verified by tests | opt-in |
| Gemini CLI | `.gemini/GEMINI.md`, `.gemini/skills/zero-scout/SKILL.md` | verified by tests | `gemini skills list --all` shows `zero-scout [Enabled]` after `gemini skills link .gemini/skills/zero-scout` |
| OpenCode | `.opencode/ADAPTER.md`, `adapter.json`, `zero-scout.ts`, `.opencode/agents/zero-scout.md`, `.opencode/plugins/zero-scout.ts` | verified by tests | `opencode agent list` shows `zero-scout (primary)`; plugin load unverified |

## Adding a new adapter

1. Create a thin pointer under `<host>/` referencing `skills/zero-scout/SKILL.md`,
   `zs.core`, and `zs.rules.authorization`.
2. Keep Markdown adapters under 80 lines and copy zero canonical rule text.
3. Register the adapter in `.agents/manifest.yaml` under `adapters:`.
4. Run `python3 -m zero_scout validate`, `python3 -m zero_scout adapters`, and `pytest`.

To claim runtime compatibility, record the host version, startup and discovery results, canonical skill and authorization rule reads, workflow load, schema conformance, and a refusal case that demonstrates the authorization gate. A CLI version check alone does not establish any of these.
