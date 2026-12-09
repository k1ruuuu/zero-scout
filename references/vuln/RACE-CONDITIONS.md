---
id: zs.ref.vuln.race
name: race-condition-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# Race Condition Playbook

## Overview

A race occurs when correctness depends on the relative ordering of operations. Security-relevant races violate a documented boundary or invariant; causes include unsynchronized access, non-atomic transitions and coordination failures. Transaction isolation is one possible control, not the definition.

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

### Consistency model and control scope

A data race is concurrent unsynchronized access to memory; a business race is an interleaving that violates a domain invariant. A runtime race detector is useful for the first but cannot prove the second. Define the operation's linearization or commitment point where practical: the observable instant at which it logically takes effect. A check and a subsequent use require a consistent state boundary if the checked condition must remain true.

Database isolation levels determine which observations and changes are permitted during concurrent transactions. Constraints, conditional updates, locks and serializable transactions have different guarantees and costs. Use the database's documented semantics, not names alone; application-level locks must cover all relevant writers. For operations across multiple services, define delivery semantics, idempotency scope, durable outcome recording and reconciliation. Exactly-once transport and exactly-once business effect are not equivalent.

Retries are normal under transient failures. The owner should decide which errors are retryable, how an existing committed outcome is recognized, and what happens if a request's outcome is unknown. Keep state and deduplication records consistent; retention must match the allowed retry window.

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

### Defensive concurrency design

| Control | Protects | Limitation | Regression focus |
|---|---|---|---|
| Unique constraint | Identity of a record or operation | Does not enforce arbitrary multi-record invariants | Final state uniqueness |
| Transaction | Atomic committed changes | Isolation policy still matters | All-or-nothing synthetic state |
| Conditional update | State-dependent transition | Needs correct authoritative predicate | Only allowed state transitions |
| Lock | Coordinated critical section | Writers must share scope and lifecycle | Invariant under controlled local scheduling |
| Idempotency | Repeated operation identity | Scope and retention required | Repeated synthetic event has one effect |
| Reconciliation | Cross-service consistency | Not instantaneous | Eventual ledger agreement |

Owner-maintained local tests should use deterministic state and bounded scheduling. Assert final state, not request timing or response order. No shared-service load testing, payment operations or real tokens are required.

## Evidence Requirements

Show the invariant, the interleaving, the resulting duplicated state and the clean-state
repeat. Presence of a key or lock alone is not evidence of safety.

### Control-assurance interpretation

Rate limiting controls workload admission, not atomicity. A sequential dictionary example cannot prove concurrent correctness. Require a supplied deterministic integration report with final committed state and documented invariant before judging the concurrency control. See zs.ref.controls.lifecycle and `zs.ref.controls.evidence`. These references do not authorize overcoming protections. In legacy lookup tables, a kill criterion is only valid with independent evidence of the assessed hypothesis; a blocked or identical response alone is inconclusive.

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

## Remediation

Move enforcement into the atomic data-layer operation and scope operation identity according to the approved domain and retry policy.

## Regression Testing

Repeat the interleaving after the fix under the same budget and verify the invariant holds.

### Case interpretation

A fictitious local ledger receives two records for one operation identifier. If the approved policy allows a reversal and a new operation, two records may be expected; if the policy requires exactly one committed effect, the local final-state report supports a defect. Distinguish duplicate logs from duplicate durable state. Fix the responsible transaction/control boundary and preserve the successful single-operation path. Recheck the result using synthetic fixtures, including expected failure and retry paths. If timing or deployment assumptions are unverified, do not extrapolate impact.

Reference: database-specific isolation documentation for the installed version, [ASVS 5.0.0](https://asvs.owasp.org/downloads/) as a general verification framework.

## References

MITRE CWE, OWASP ASVS, `zs.ref.foundations.invariants`.

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Double redemption | Coupon, credit, gift card endpoint | Money: single-use value consumed twice | Understand sequence from owned test fixtures | Atomicity and scope independently verified; key presence alone leaves atomicity and scope still unverified |
| Double approval | Approval or vote endpoint | Integrity: one identity counted twice | Use distinct owned test accounts | Server enforces one action per identity |
| Token reuse race | One-time token endpoint | Authentication: token accepted twice | Inspect token lifecycle in owned account | Token invalidated atomically |

Do not flood endpoints. Any concurrent proof must stay inside the declared request budget
from `zs.ref.enum.rate-limits` and use P06 tier 2 with an `isolation_ref`.
