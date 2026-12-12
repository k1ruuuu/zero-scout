# Zero-Scout Foundation — Design Spec

Historical design record. For the current layout, see
[Zero-Scout Architecture](../../ARCHITECTURE.md).

- **Status:** approved (2026-12-05)
- **Scope:** Iteration 1 — foundation + core skill
- **Owner:** zero-scout maintainers

## 1. Problem

Security research knowledge for AI agents is currently duplicated across agent-specific
skills. Every adapter re-states the same methodology, so fixes drift and behavior differs
between Codex, Claude Code, OpenCode, Gemini CLI, and others.

Zero-Scout solves this with **one canonical capability layer** plus thin adapters. The AI
model remains the customer's own model; Zero-Scout supplies capability, not inference.

## 2. Goals

1. One canonical source of truth for methodology, rules, and output contracts.
2. Agent-neutral core: no adapter contains methodology.
3. Portable: using the skill requires only a Markdown reader; code is optional.
4. Validatable: a CI-friendly command detects broken references and duplicated content.
5. Incremental: the 11-phase roadmap is declared up front; only Phase 01 is implemented now.

## 3. Non-goals (iteration 1)

- No recon/scanning/exploit engine implementations.
- No deep `references/` content beyond index + glossary.
- No fully functional Go scanner, TypeScript integration, or Bash automation.
- No post-exploitation (Phase 07) or track-clearing (Phase 08) content — contracts only.
- No license file is included; the owner must choose one before distribution.

## 4. Architecture

```
AI Agent (Codex / Claude Code / OpenCode / Gemini CLI / other)
    -> manifest.yaml           universal discovery + activation contract
    -> manifest.yaml       canonical registry & phase graph
    -> skills/zero-scout/SKILL.md  canonical capability layer (the "brain")
    -> skills/zero-scout/rules/*   canonical rules, lazy-loaded
    -> workflows/*.yaml            orchestration (inputs, outputs, gates)
    -> references/*                deep knowledge, lazy-loaded
    -> templates/*                 output contracts
    -> scripts/zero_scout          OPTIONAL programmatic validation
    -> integrations/*              OPTIONAL external tool contracts
```

### 4.1 Responsibility boundary (hard rule)

| Layer | Owns | Never contains |
|---|---|---|
| `skills/` | Methodology, tactics, validation criteria, evidence rules, severity policy | Agent names, adapter mechanics, config formats |
| `.agents/` | Discovery, activation, authorization gate, registry, finding schema | Methodology or security technique detail |
| `.claude/`, `.opencode/`, `.codex/` | Native pointers, frontmatter, runtime glue | Canonical rule bodies or duplicated workflow prose |
| `workflows/` | Order, inputs, outputs, gates, IDs | Re-written methodology |
| `references/` | Deep technical knowledge | Orchestration state |
| `templates/` | Presentation shape | Decision logic |

Rule of thumb: **adapters may contain a one-line pointer, never the rule body.**
If a paragraph would need syncing in two places, it belongs in one canonical file and the
other place must reference it by ID.

### 4.2 Canonical IDs

Every reusable unit has a stable ID in `manifest.yaml`:

- `zs.core` — the core skill
- `zs.rules.authorization`, `zs.rules.validation`, `zs.rules.evidence`
- `zs.workflow.core-loop`, `zs.graph.phases`
- `zs.contract.skill`, `zs.contract.adapter`, `zs.schema.finding`

References use IDs, not copied text. The validator resolves IDs to paths and fails on
missing targets.

## 5. Core skill design

`skills/zero-scout/SKILL.md` is intentionally lean. It contains:

1. Role and objective.
2. Hard gates (authorization, scope, evidence) as short enforcement pointers.
3. Operating loop: intake -> scope -> recon -> enumerate -> research -> audit -> validate -> report.
4. Decision rules: stop conditions, confidence levels, escalation paths.
5. Finding validation gate (7 questions) and kill criteria.
6. Evidence/redaction discipline.
7. Severity policy and reporting contract.
8. Lazy-loading policy for `references/`.

Deep rules live in `skills/zero-scout/rules/` and are loaded only when needed.

## 6. Phase graph

| ID | Phase | Status (iter 1) |
|---|---|---|
| P01 | Core Skill Architecture | active |
| P02 | Reconnaissance Engine | contract only |
| P03 | Scanning & Enumeration | contract only |
| P04 | Vulnerability Research | contract only |
| P05 | Source Code Auditing | contract only |
| P06 | Exploit Validation | contract only |
| P07 | Maintaining Access | optional, contract only |
| P08 | Covering Tracks | optional, contract only |
| P09 | Bug Bounty Workflows | contract only |
| P10 | Report Generation | contract only |
| P11 | Multi-Agent Compatibility | partial (adapters) |

## 7. Execution layer

- `scripts/zero_scout/` is a Python 3.12+ CLI with `validate`, `list`, `info`.
- PyYAML is the only runtime dependency, needed **only** for the optional validator.
- `scripts/checks.sh` is a Bash convenience wrapper (stub).
- Go and TypeScript directories contain placeholder files only in this iteration.
- Tests use Pytest and cover: manifest integrity, reference resolution, boundary
  enforcement (no duplicated canonical text in adapters), finding schema/template parity,
  and CLI exit codes.

## 8. Language policy

All committed content is English. User-facing conversation may be in Indonesian.

## 9. Verification plan

1. `python3 -m zero_scout validate` exits 0 with all references resolving.
2. Pytest suite passes.
3. `scripts/checks.sh` runs both checks.
4. Manual review: no adapter restates a canonical rule body.

## 10. Risks / decisions deferred

- No `LICENSE` file exists — owner must select a license.
- Gemini CLI adapter currently relies on the universal `AGENTS.md`; a native adapter can be
  added later without changing the core.
- Adapter files must stay thin as the framework grows; the boundary test enforces this.
