---
id: zs.ref.correlation.method
name: candidate-correlation-method
version: 0.1.0
canonical_source: true
---

# Candidate Correlation Method

P04 and P05 are parallel branches from the P03 surface map. This reference defines how
their outputs meet before P06.

## Branch contract

| Branch | Starts from | Produces | Never does |
|---|---|---|---|
| P04 behavioral research | Surface map | Candidates with observed boundary | Wait for source leads or consume them as input |
| P05 source audit | Authorized repository at a pinned commit | Source leads with reachability | Feed leads back into P04 |

## Correlation steps

1. Intake both inventories and verify identical `authorization_ref`.
2. Index records by root cause, endpoint/component, boundary, and evidence reference.
3. Classify each pair as merged, independent, conflicting, or insufficient.
4. Produce a correlation record with explicit source IDs and a `next_action`.

## Why the node exists

Without an explicit correlation node, P04 and P05 form a semantic loop: P05 waits for P04,
while P04 treats P05 as input. The node makes both branches terminal and gives P06 exactly
one input contract.

## What correlation does not do

- It does not run a PoC or decide severity.
- It does not convert a lead into a finding.
- It does not authorize new testing.

Those decisions remain in `zs.rules.validation`, `zs.rules.poc-discipline`, and
`zs.rules.authorization`.
