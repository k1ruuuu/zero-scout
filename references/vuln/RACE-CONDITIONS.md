---
id: zs.ref.vuln.race
name: race-condition-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# Race Condition Playbook

## Overview

A race occurs when concurrent operations observe the same shared state before either commits.
The defect is in transaction isolation, not in the endpoint name.

## Security Model

Shared state (balance, coupon, approval, token) has an invariant that must hold across
concurrent actors. Locks, idempotency keys and database isolation are controls, not proof.

## Technical Background

TOCTOU, lost updates, read-modify-write sequences and distributed consistency all produce
races. A single-request idempotency key helps only if it is enforced atomically and scoped to
the same resource.

### Concurrency, atomicity and consistency

A race exists when an outcome depends on the ordering of operations accessing shared state. Define the protected invariant and the transaction boundary before attributing a defect. A database isolation level, row lock, compare-and-set operation, uniqueness constraint and idempotency policy solve different problems. A lock is meaningful only when every writer respects it and the protected state is covered. An idempotency key must have a documented scope, retention policy and consistent association with the committed operation.

Distributed services add delivery retries and uncertain outcomes: distinguish at-least-once delivery from application-level duplicate effects. Keep ledger changes and deduplication state consistent, and use reconciliation where external operations cannot share a transaction. TOCTOU describes a separation between a check and subsequent use; not every intermittent error is a race.

Use deterministic local concurrency tests with controlled scheduling and synthetic state to verify invariants. Check final database state and audit records, not response order. Do not use production load, real payments, or indiscriminate parallel requests as evidence.

### Advanced mechanism and trust model

Concurrency safety is about ordering and shared invariants, not request volume. Distinguish a language memory data race from a business-level race, a database isolation anomaly, and duplicate delivery. A process lock may protect only one process. A database constraint or transaction can establish stronger invariants across workers when used correctly. External effects require explicit coordination and reconciliation.

## Classification

CL-RACE (CWE-362/CWE-367) in `zs.ref.taxonomy.registry`; money impact may also involve
CL-BUSINESS.

## Root Cause

Check-then-act without atomic commitment, non-unique idempotency scope, or a lock that does
not cover the full transaction.

## Preconditions

Owned fixtures, documented invariant, request budget from `zs.ref.enum.rate-limits`, and
P06 tier 2 with an isolation_ref for any concurrent proof.

**Phase boundary:** P04 is read-only and limited to authorized source/configuration review or already supplied redacted observations. State-changing checks, if required, are P06 only, with explicit written authorization, isolation, owner review and cleanup obligations. No live exploitation, credential reuse, real user data or destructive activity is authorized by this playbook.

## Security Controls

Atomic compare-and-set, transactions with appropriate isolation, unique idempotency keys,
distributed locks with correct scope and single-use enforcement in the data layer.

### Advanced control assurance

| Control area | Design invariant and rationale | Defensive verification evidence |
|---|---|---|
| Atomic transition | A protected invariant must remain true across the full commit boundary. | Review transaction design and deterministic local final-state tests using synthetic records. |
| Database isolation | Isolation guarantees vary by database and configuration; application-level correctness depends on actual transaction semantics. | Review versioned database configuration and developer-provided integration records, not timing-only observations. |
| Idempotency | Scope the key to the intended operation and bind its result to committed state; document retention and retry policy. | Review local duplicate-delivery fixture outcomes and audit ledger consistency. |
| Locks and constraints | Locks protect only resources and writers covered by the lock scope. Uniqueness constraints enforce a distinct property. | Review owner-provided design and tests across supported execution contexts. |
| TOCTOU and state lifecycle | The state used for a decision must still satisfy the policy when the action commits. | Review local state-transition assertions and transaction boundary design. |
| Distributed effects | Retries, queues and uncertain outcomes require durable state and reconciliation; exactly-once claims need precise scope. | Use deterministic mocked event delivery and check final effects, not response order. |

## Evidence Requirements

Show the invariant, the interleaving, the resulting duplicated state and the clean-state
repeat. Presence of a key or lock alone is not evidence of safety.

## False Positive

A key/lock that is correctly atomic and scoped; a queue that serializes the operation; a UI
disable that is backed by server enforcement.

## False Negative

Single-threaded replay may miss a distributed race; a lock may exist only at the gateway; an
idempotency key may be per-session rather than per-resource.

## Impact Analysis

Quantify duplicated money, votes or approvals using owned fixtures only.

## Lab Case Studies

- Two owned coupon uses with non-atomic check: double redemption in lab.
- Per-session key reused across resources: idempotency scope failure.
- Approval endpoint without transaction isolation: duplicated state change.

### Worked assurance case

A mock service receives two deliveries with the same operation identity. Its policy allows delivery retries but requires exactly one committed ledger effect. The saved local test shows one effect and two acknowledgement records. This is expected behavior. If only acknowledgements are available, final-state safety remains unverified.

**Decision rule:** distinguish a documented control defect, expected behavior, insufficient evidence and a confirmed defect in a synthetic fixture. Never infer production impact from the fixture alone.

## Remediation

Move enforcement into the atomic data-layer operation and scope keys to the resource.

## Regression Testing

Repeat the interleaving after the fix under the same budget and verify the invariant holds.

### Acceptance and regression contract

Preserve positive and negative local controls; record version, policy identifier, fixture provenance, expected result, actual result and remaining coverage gaps. A passing test covers only its stated invariant. P04 remains read-only; changes to real deployments require separate owner authorization and rollback.

## References

[OWASP ASVS 5.0.0](https://asvs.owasp.org/downloads/) for application control context; consult the deployed database's exact transaction-isolation documentation for guarantees. No load or live concurrency testing is authorized.


MITRE CWE, OWASP ASVS, `zs.ref.foundations.invariants`.

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Double redemption | Coupon, credit, gift card endpoint | Money: single-use value consumed twice | Understand sequence from owned test fixtures | Atomicity and scope independently verified; key presence alone leaves atomicity and scope still unverified |
| Double approval | Approval or vote endpoint | Integrity: one identity counted twice | Use distinct owned test accounts | Server enforces one action per identity |
| Token reuse race | One-time token endpoint | Authentication: token accepted twice | Inspect token lifecycle in owned account | Token invalidated atomically |

Do not flood endpoints. Any concurrent proof must stay inside the declared request budget
from `zs.ref.enum.rate-limits` and use P06 tier 2 with an `isolation_ref`.
