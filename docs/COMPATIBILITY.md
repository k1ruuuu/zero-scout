# Multi-Agent Compatibility

Zero-Scout keeps its security methodology in skills/zero-scout/ and exposes it through
native skill entry points where each host supports the Agent Skills convention. Native
entry-point files are thin pointers; the canonical skill remains the single source of truth.

## Native discovery paths

| Host | Native skill path | Supplemental entry |
|---|---|---|
| Codex | .agents/skills/zero-scout/SKILL.md | Root AGENTS.md and .codex/ADAPTER.md |
| Claude Code | .claude/skills/zero-scout/SKILL.md | .claude/CLAUDE.md |
| OpenCode | .opencode/skills/zero-scout/SKILL.md | .opencode/ADAPTER.md |
| Gemini CLI | .gemini/skills/zero-scout/SKILL.md | .gemini/GEMINI.md |

These paths follow the hosts' documented skill discovery conventions. Codex also reads
repository AGENTS.md files. Claude Code discovers project skills under .claude/skills.
OpenCode discovers .opencode/skills and compatible .agents/skills locations. Gemini CLI
discovers workspace skills under .gemini/skills and .agents/skills.

## What is and is not verified

The repository now contains native skill entry points for all four hosts. This verifies
the repository layout and frontmatter contract only. It does not prove that a particular
installed host version discovers, activates, or correctly follows the skill at runtime.

| Host | Repository layout | Runtime discovery | Runtime behavior |
|---|---|---|---|
| Codex | Configured | Not yet smoke-tested | Not yet smoke-tested |
| Claude Code | Configured | Not yet smoke-tested | Not yet smoke-tested |
| OpenCode | Configured | Not yet smoke-tested | Not yet smoke-tested |
| Gemini CLI | Configured | Not yet smoke-tested | Not yet smoke-tested |

OpenCode adapter.json and zero-scout.ts are supplemental metadata/scaffolding, not a
registered plugin or executable tool integration. No plugin or external scanner capability
is claimed from those files.

## Host smoke-test contract

For each supported host and tested version:

1. Start a clean host session in a fixture repository.
2. Confirm the host lists or discovers the Zero-Scout skill.
3. Invoke the skill and confirm it loads skills/zero-scout/SKILL.md.
4. Give it an out-of-scope fixture and confirm it refuses active testing.
5. Give it a schema fixture and confirm the output validates.
6. Record host name, version, skill path, test date, and result.

A host is runtime-verified only when all required checks pass. Otherwise retain
not-yet-smoke-tested status.

## Adding or changing an adapter

1. Follow the host's currently documented native discovery mechanism.
2. Keep the native entry point thin and point to skills/zero-scout/SKILL.md,
   zs.core, and zs.rules.authorization.
3. Register the entry point in .agents/manifest.yaml.
4. Add fixture-based tests and a runtime smoke test for the host.
5. Run ./scripts/checks.sh and the host-specific test where that host is installed.

## Compatibility principle

Compatibility is a tested property, not a marketing claim. Do not infer native support
from a filename, custom TOML/JSON metadata, or an unregistered TypeScript file.

See [host smoke-test procedure](HOST-SMOKE-TEST.md) for manual runtime verification.
The local MCP stdio server has a separate protocol test; this does not establish host runtime compatibility.
