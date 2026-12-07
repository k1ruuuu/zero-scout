# Zero-Scout P03 — Scanning & Enumeration Engine — Design Spec

- **Status:** approved (2026-12-05)
- **Depends on:** P02 (reconnaissance asset inventory)
- **Scope:** methodology, workflow, contracts, deterministic surface-map validator, tests

## 1. Objective

Convert an authorized asset inventory into a surface map that P04 can test. Enumeration
discovers *where* to look — endpoints, parameters, services, methods, roles — without
testing whether a vulnerability exists.

## 2. Decisions

- **No active scanner implementation.** All probes remain methodology and contracts;
  the only executable code validates a surface map file locally.
- **Authorization is per asset.** A written scope for a program does not automatically
  authorize every discovered host; `authorization_ref` is mandatory in the surface map.
- **Non-destructive only.** No state changes, credential guessing, fuzzing payloads with
  side effects, or load testing. See `zs.rules.active-safety`.
- **No duplicated validation logic.** Extract a generic collection validator used by both
  `assets.py` (P02) and `surfaces.py` (P03); phase-specific rules stay in their own modules.

## 3. Deliverables

| ID | File | Purpose |
|---|---|---|
| `zs.phase.enumeration` | `skills/zero-scout/phases/P03-enumeration.md` | Canonical enumeration methodology |
| `zs.rules.active-safety` | `skills/zero-scout/rules/ACTIVE-SAFETY.md` | Safe active-probing rule |
| `zs.ref.enum.surface-map` | `references/enumeration/SURFACE-MAP.md` | Surface classes and required fields |
| `zs.ref.enum.rate-limits` | `references/enumeration/RATE-LIMITS.md` | Request budget and stop thresholds |
| `zs.workflow.enumeration` | `workflows/enumeration.yaml` | E01-E06 orchestration and gates |
| `zs.schema.surface` | `.agents/contracts/surface-schema.yaml` | Surface map contract |
| — | `templates/surface-map.md` | Surface map presentation shape |
| — | `integrations/contracts/enumeration-tool.yaml` | Future tool adapter contract |
| — | `scripts/zero_scout/schema_tools.py` | Shared collection validator |
| — | `scripts/zero_scout/surfaces.py` | Surface map validator |
| — | `tests/test_enumeration.py` | Coverage for the above |

## 4. Data flow

```
P02 asset inventory -> authorization check -> host/service discovery -> endpoint/API
    -> parameter and role mapping -> fingerprinting -> zs.schema.surface -> P04
```

Every surface references an `asset_id` from the P02 inventory.

## 5. Validator behavior

`python3 -m zero_scout surfaces <surface-map.yaml>` loads `zs.schema.surface` and checks
top-level fields, per-surface fields, enum values, duplicate IDs, boolean `auth_required`,
forbidden secret-like fields, and that `authorization_ref` exists when an active source is
declared. It prints a summary and exits non-zero on errors. No target is contacted.

## 6. Verification

- Existing 31 tests remain green after the validator refactor.
- New tests cover the shared validator, surface schema, workflow references, phase status,
  tool slot status, and CLI behavior.
- `zero_scout validate` still passes with the expanded registry.

## 7. Non-goals

- No DNS/HTTP/port scanning code.
- No exploitation, injection payloads, or credential checks.
- No Go source; the scanner slot stays `contract-only`.
