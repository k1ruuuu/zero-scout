---
id: zs.ref.foundations.invariants
name: security-invariants
version: 0.1.0
canonical_source: true
---

# Security Invariants

An invariant is a condition that must hold before and after every operation. Violating one
is a stronger finding than a strange-looking response.

## Common invariants

- A request may read or write only objects owned by the authenticated principal.
- A privileged action requires a newly verified privilege state, not a client flag.
- A single-use value cannot be consumed twice.
- A cached private response cannot be served to a different principal.
- A signature verifies both origin and the exact bytes being consumed.
- A state transition cannot skip a required predecessor.
- A device cannot accept an unsigned update.

## Testing

State the invariant in the candidate. Show the before state, the operation, and the after
state that violates it. If the invariant is not documented, derive it from the intended
business or security rule and mark it as a hypothesis.
