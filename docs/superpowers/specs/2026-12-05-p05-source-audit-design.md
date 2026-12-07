# Zero-Scout P05 — Source Code Auditing — Design Spec

- **Status:** approved (2026-12-05)
- **Depends on:** P01 (core); P04 consumes P05 leads
- **Scope:** methodology, source-evidence rule, reachability and multi-language pattern
  references, workflow, source-lead contract, deterministic validator, tests

## 1. Objective

Find leads in authorized source code and prove that each lead is reachable from a real
entry point in the pinned revision. P05 answers "what does the code do"; P04/P06 answer
"what does the running system do".

## 2. Decisions

- **Leads, not findings.** A source lead never claims production behavior.
- **Commit pinning is mandatory.** Every lead records the repository reference and commit.
- **Reachability is a first-class field.** Unreachable, dead, and test-only code is killed
  or marked accordingly.
- **Multi-language, Python-first.** Pattern reference covers Python, TypeScript/JavaScript,
  Go, and Bash; no language runtime is required to use the skill.
- **No duplicated validation logic.** `leads.py` uses the same `schema_tools.validate_collection`
  as P02-P04.

## 3. Deliverables

| ID | File | Purpose |
|---|---|---|
| `zs.phase.source-audit` | `skills/zero-scout/phases/P05-source-audit.md` | Canonical audit methodology |
| `zs.rules.source-evidence` | `skills/zero-scout/rules/SOURCE-EVIDENCE.md` | Evidence and reachability rule |
| `zs.ref.audit.reachability` | `references/audit/REACHABILITY.md` | Entry points, call paths, gating |
| `zs.ref.audit.patterns` | `references/audit/PATTERNS.md` | Multi-language audit patterns |
| `zs.workflow.source-audit` | `workflows/source-audit.yaml` | A01-A06 orchestration |
| `zs.schema.source-lead` | `.agents/contracts/source-lead-schema.yaml` | Lead contract |
| — | `templates/source-lead.md` | Lead presentation shape |
| — | `integrations/contracts/audit-tool.yaml` | Future tool adapter contract |
| — | `scripts/zero_scout/leads.py` | Lead validator |
| — | `tests/test_source_audit.py` | Coverage |

## 4. Data flow

```
authorized repo + pinned commit -> entry points -> pattern search -> call-path check
    -> zs.schema.source-lead -> P04 hypothesis / P06 validation
```

## 5. Validator behavior

`python3 -m zero_scout leads <file>` checks top-level fields, per-lead fields, enum values,
duplicate IDs, forbidden secret-like fields, and that killed leads carry a reason and
promoted leads carry a `validation_ref`. No repository is fetched and no network call is
made.

## 6. Verification

- Existing 66 tests remain green.
- New tests cover schema/template parity, workflow references, phase status, rule
  registration, CLI behavior, and that source leads are not described as findings.

## 7. Non-goals

- No git cloning, grep runner, or AST parser.
- No runtime proof of exploitability (P06) and no report text (P10).
