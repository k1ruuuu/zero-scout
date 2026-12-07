---
id: zs.ref.reporting.severity
name: severity-arguments
version: 0.1.0
canonical_source: true
---

# Severity Arguments and Downgrade Counters

Severity follows demonstrated impact in `zs.core`. When a triage default underrates a
finding, argue with facts.

## Building a severity argument

State four things in order:

1. **Position** — what access the attacker starts with (unauthenticated, low-privilege).
2. **Action** — what the flaw lets the attacker do.
3. **Scope** — which users, tenants, assets, or funds are affected.
4. **Evidence** — the P06 observation proving all three.

## Countering common downgrades

| Triage response | Factual counter |
|---|---|
| Default VRT/CVSS underrates impact | Show the demonstrated boundary crossing and scope of affected users/data |
| "Theoretical" or "informational" | Point to the clean-state PoC and observed state change |
| "Requires user interaction" | Measure exact friction (e.g., zero-click, one click on normal flow) |
| Chained finding scored on one link | Reference every proven link in the chain and the combined impact |

Never argue by repeating adjectives ("critical", "catastrophic"). If the evidence does
not support a higher rating, accept the lower rating or prove the missing link in P06.
