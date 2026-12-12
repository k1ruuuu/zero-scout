# Zero-Scout P11 — Multi-Agent Compatibility — Design Spec

Historical design record. For the current repository layout and host setup, see
[Host Compatibility](../../COMPATIBILITY.md).

- **Status:** approved (2026-12-05)
- **Depends on:** P01 (universal contract and canonical core)
- **Scope:** Gemini CLI thin adapter, JSON/TOML adapter syntax validation, CLI adapter
  matrix, compatibility documentation, tests

## 1. Objective

Complete the multi-agent compatibility layer so Codex, Claude Code, OpenCode, Gemini CLI,
and any `AGENTS.md`-compatible agent load the exact same canonical methodology without
duplicating rules.

## 2. Decisions

- **Add `.gemini/GEMINI.md`** as a thin pointer, matching `.claude/CLAUDE.md`.
- **Validate native adapter formats** in `validate.py` using Python stdlib (`json` and
  `tomllib`) with zero new dependencies.
- **Enforce `zs.core` and `zs.rules.authorization` references** across registered adapters.
- **No methodology in adapters.** Every adapter remains a thin pointer under 80 lines.

## 3. Deliverables

| File | Purpose |
|---|---|
| `.gemini/GEMINI.md` | Thin pointer for Gemini CLI |
| `docs/COMPATIBILITY.md` | Supported agents, discovery mechanisms, and adapter guide |
| `scripts/zero_scout/validate.py` | Scan `.gemini`, validate JSON/TOML adapter syntax |
| `scripts/zero_scout/cli.py` | `adapters` subcommand |
| `tests/test_compatibility.py` | Coverage for adapters, formats, CLI, and P11 status |

## 4. Verification

- Existing 173 tests remain green.
- New tests verify `.gemini/GEMINI.md`, JSON/TOML parsing, `zero_scout adapters`,
  manifest/phase-graph `P11` status `available`, and boundary compliance.
