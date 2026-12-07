---
id: zs.ref.bounty.duplicate
name: duplicate-discipline
version: 0.1.0
canonical_source: true
---

# Duplicate Review Discipline

Submitting multiple reports for one root cause damages credibility and triggers
duplicate closures.

## Root-cause comparison

Check before submitting:

1. Is the underlying flaw in the same endpoint, parameter, middleware, or component?
2. Would one code fix close both findings?
3. Do both findings cross the same security boundary?

If yes, treat them as one root cause.

## Chains and related findings

- Combine chained primitives into one report when the impact depends on the chain.
- Cross-reference related submissions explicitly instead of hiding the link.
- Submit a second finding separately only when it has an independent root cause and a
  materially distinct impact.

## Recording the check

Record what was compared in `duplicate_check_ref` (disclosed reports, your own prior
submissions, and related open candidates) so a reviewer sees why the submission is unique.
