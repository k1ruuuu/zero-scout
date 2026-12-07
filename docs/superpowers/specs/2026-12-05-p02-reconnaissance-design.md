# Zero-Scout P02 — Reconnaissance Engine — Design Spec

- **Status:** approved (2026-12-05)
- **Depends on:** P01 (foundation + core skill)
- **Scope:** methodology, workflow, contracts, deterministic inventory validator, tests

## 1. Objective

Produce a trustworthy in-scope asset inventory that P03 can enumerate. Reconnaissance
must never claim a vulnerability on its own and must never contact a target without
authorization.

## 2. Decisions

- **No active scanner in this phase.** Public/passive orientation only, with active
  enumeration deferred to P03 behind an authorization gate.
- **Intelligence stays in Markdown/YAML.** `scripts/zero_scout/assets.py` only validates
  and summarizes an inventory file; it makes no network requests.
- **Ownership triage is a canonical rule**, not a tool feature. Namespace collisions
  (a brand name shared by unrelated organizations) are the main source of false positives.
- **Every asset carries provenance and a timestamp.** An asset without a source is not
  usable evidence.

## 3. Deliverables

| ID | File | Purpose |
|---|---|---|
| `zs.phase.recon` | `skills/zero-scout/phases/P02-reconnaissance.md` | Canonical recon methodology |
| `zs.rules.scope-triage` | `skills/zero-scout/rules/SCOPE-TRIAGE.md` | Ownership/name-collision rule |
| `zs.ref.recon.taxonomy` | `references/recon/ASSET-TAXONOMY.md` | Asset classes and qualifying evidence |
| `zs.ref.recon.sources` | `references/recon/PASSIVE-SOURCES.md` | Public source categories and limits |
| `zs.workflow.recon` | `workflows/recon.yaml` | R01-R06 orchestration and gates |
| `zs.schema.asset` | `.agents/contracts/asset-schema.yaml` | Asset inventory contract |
| — | `templates/asset-inventory.md` | Inventory presentation shape |
| — | `integrations/contracts/recon-tool.yaml` | Future tool adapter contract |
| — | `scripts/zero_scout/assets.py` | Deterministic validator |
| — | `tests/test_recon.py` | Coverage for the above |

## 4. Data flow

```
scope document -> seeds -> passive expansion -> scope triage -> prioritized inventory
                                                                  |
                                                                  v
                                                        P03 enumeration input
```

## 5. Validator behavior

`python3 -m zero_scout assets <inventory.yaml>` loads the schema registered as
`zs.schema.asset` and checks top-level fields, per-asset fields, enum values, duplicate
IDs, and that only in-scope/confirmed assets are candidates for active testing. It prints
a summary and exits non-zero on errors. No target is contacted.

## 6. Verification

- Existing 18 tests remain green.
- New tests cover schema validation, template parity, workflow reference resolution,
  phase status, and CLI behavior.
- `zero_scout validate` still passes with the expanded registry.

## 7. Non-goals

- No DNS/HTTP/TLS scanning implementation.
- No exploitation, credential checks, or state-changing requests.
- No GitHub/API tokens or keys in the repository.
