---
id: zs.ref.graph.attack-surface
name: attack-surface-graph
version: 0.1.0
canonical_source: true
---

# Attack Surface Graph

The graph connects records that already exist in the inventory; it never invents assets,
endpoints, or relationships.

## Node types

| Collection | Node type |
|---|---|
| `assets` | `asset` |
| `surfaces` | `surface`, plus `identity` when type is `role` |
| `leads` | `source-lead` |
| `candidates` | `candidate` |
| `correlations` | `correlation` |
| `validations` | `validation` |
| `findings` | `finding` |

## Edge types

| Edge | Meaning |
|---|---|
| `asset -> surface` | `exposes` |
| `surface -> candidate` | `hypothesis_for` |
| `candidate -> correlation` | `correlated_with` |
| `source-lead -> correlation` | `correlated_with` |
| `candidate -> validation` | `tested_by` |
| `validation -> finding` | `produced` |

## Uses

- Find which surfaces still have no candidate (coverage gaps).
- Trace a finding back to the asset and source lead that produced it.
- Find candidates that share a surface but were never correlated.

## Limits

A graph is a local index of declared records. It does not prove reachability, ownership,
exploitability, or authorization. Cross-reference validation remains in `zs.rules.candidate-correlation`
and `zs.rules.validation`.
