---
id: zs.universal.entry
name: zero-scout-universal-entry
version: 0.1.0
---

# AGENTS.md — Zero-Scout Universal Entry Point

Zero-Scout is a **security research capability layer**, not a model. Your own model and
tools remain unchanged. This file is the universal discovery contract; all methodology
lives in one canonical skill.

## Activation

1. Read `.agents/manifest.yaml` for the canonical registry and phase graph.
2. Load the skill with ID `zs.core` at `skills/zero-scout/SKILL.md`.
3. Follow that skill's operating loop. Load rules and references on demand.
4. Emit findings using `zs.schema.finding` and the templates in `templates/`.

Do not search other directories for a second copy of the methodology. If a file appears
to restate it, that file is an adapter pointer, not the source of truth.

## Hard gate

Apply `zs.rules.authorization` before any active testing. No written scope, no active
testing. Stop on scope ambiguity. Use test accounts you control; never use real user data
as PoC material.

## Responsibility boundary

| Directory | Role |
|---|---|
| `skills/` | Canonical methodology, rules, and validation criteria |
| `.agents/` | Discovery, activation, registry, finding schema |
| `.claude/`, `.opencode/`, `.codex/` | Native pointers only |
| `workflows/` | Order, inputs, outputs, gates |
| `references/` | Deep knowledge, lazy-loaded |
| `templates/` | Output shape |
| `scripts/`, `integrations/` | Optional programmatic execution |

An adapter may contain a one-line pointer to a canonical ID. It must never contain the
rule body. Add knowledge once, reference it by ID everywhere else.

## Optional tooling

`scripts/zero_scout` provides `validate`, `list`, `info`, `assets` (inventory check),
`surfaces` (surface map check), `candidates` (candidate check), `leads` (source lead check),
`validations` (validation record check), `sessions` (access session check), `cleanups`
(cleanup record check), `submissions` (submission check), `findings` (finding check), and
`render` (Markdown rendering), and `adapters` (host adapter check) for repository
integrity. These commands make no network requests and are not required to use the skill.
