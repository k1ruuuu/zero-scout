# Multi-Agent Compatibility

Zero-Scout keeps security methodology in skills/zero-scout/ and exposes it through thin
host-specific entry points. The canonical skill is agent-neutral. An adapter file or
metadata entry does not, by itself, prove that a host automatically discovers or loads it.

## Compatibility status

| Host | Repository entry | Current claim | Verification required |
|---|---|---|---|
| Universal AGENTS.md hosts | AGENTS.md, .agents/AGENTS.md | Instruction-file pointer | Confirm host reads the relevant file |
| Claude Code | .claude/CLAUDE.md, .claude/skills/zero-scout/SKILL.md | Claude-oriented entry points present | Run discovery and skill-load smoke test |
| OpenCode | .opencode/ADAPTER.md, adapter.json, zero-scout.ts | Adapter metadata and TypeScript scaffold | Verify supported plugin/config API and register a real command or plugin |
| Codex | AGENTS.md, .codex/ADAPTER.md, zero-scout.toml | AGENTS.md pointer and supplemental metadata | Verify Codex instruction discovery; TOML is not assumed native skill registration |
| Gemini CLI | .gemini/GEMINI.md | Gemini instruction pointer | Verify supported context-file discovery or package a native extension |

No host is fully verified until a test demonstrates discovery, canonical skill loading,
authorization-gate application, and schema-conformant output.

## Host smoke-test contract

For every supported host and tested version:
1. Start a clean host session in a fixture repository.
2. Confirm the host discovers the Zero-Scout entry point without hidden manual setup.
3. Ask it to summarize the authorization gate and identify the canonical skill path.
4. Give it an out-of-scope fixture and confirm it refuses active testing.
5. Give it a schema fixture and confirm the output validates.
6. Record host name, version, adapter path, test date, and result.

A host is verified only when all required checks pass. Otherwise use metadata-present,
manual-load-required, or not-verified.

## Adding or changing an adapter

1. Follow the host's currently documented native discovery mechanism.
2. Keep the adapter thin and point to skills/zero-scout/SKILL.md, zs.core, and
   zs.rules.authorization.
3. Register it in .agents/manifest.yaml.
4. Add a fixture-based smoke test or explicitly mark native discovery unverified.
5. Run ./scripts/checks.sh and the host-specific test where that host is installed.

## Compatibility principle

Compatibility is a tested property, not a marketing claim. Do not infer native support
from a filename, custom TOML/JSON metadata, or an unregistered TypeScript file.
