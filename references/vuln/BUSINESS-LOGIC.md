---
id: zs.ref.vuln.business-logic
name: business-logic-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# Business Logic Playbook

## Overview

Business logic abuse uses a valid workflow in an unintended way. The defect is in the model
of allowed transitions, roles and quantities, not in a parser.

## Security Model

Define which roles may perform which transitions, what invariants bound quantities, and
which state combinations are impossible. The server owns those rules; the client only proposes.

## Technical Background

Workflows (cart, approval, redemption, entitlement) are state machines. Rules live in domain
services, policy engines and databases; a client-side check is not enforcement.

### Invariants and state transitions

An invariant is a condition that must remain true across all allowed transitions: for example, an order total equals the sum of server-priced items under an approved pricing policy, or an entitlement is active only while its grant remains valid. Express invariants as owner-approved rules rather than assumptions about a UI. Document actors, preconditions, allowed transitions, side effects and audit requirements.

Use authoritative server data for prices, currency, rounding and authorization. Distinguish validation of an input's type and range from validation of its business meaning. A legitimate exception, refund or administrative adjustment is not a bypass when it is explicitly authorized and audited. Multi-step workflows should persist the necessary state and re-evaluate relevant prerequisites at the point of commitment.

Regression tests should use synthetic orders and ledgers, deterministic rounding, explicit state transitions and no real payments. Verify that normal flows succeed and invalid transitions fail without leaving inconsistent records. Prefer transaction-level assertions of final state over a success response alone.

### Formalize business invariants

Business correctness is defined by the owner-approved domain rules, not by the request structure. Describe each entity with a lifecycle, authoritative data sources, allowed actors, permissible transitions and side effects. Separate state invariants (what must be true at rest), transition invariants (what must be true before and after a change) and conservation invariants (what quantity may move between records but cannot appear or disappear unexpectedly).

For monetary data, use a documented currency and precision model; decide how discounts, rounding, taxation, refunds and adjustments are represented. A successful refund may legitimately differ from a purchase total according to policy. Preserve auditability for manual overrides. A transition that is valid in one state may not be valid in another; avoid relying on client UI state or cached eligibility as the authority.

For entitlements, invitations and approvals, define ownership, grant lifetime, use limits and the conditions for revocation. Distinguish validation, authorization and transactional commitment. In asynchronous systems, define when an operation is accepted, committed, retried, reconciled or compensated. The system may be temporarily inconsistent while still satisfying a documented eventual invariant.

## Classification

CL-BUSINESS (CWE-840) in `zs.ref.taxonomy.registry`; distinguish money, integrity and
authorization boundaries.

## Root Cause

Trusting client amounts, assuming step order, missing invariant checks, or applying a discount
outside the transaction that validates it.

## Preconditions

Owned accounts and fixtures, a documented expected workflow, and authorization covering any
controlled-state test.

**Phase boundary:** P04 is read-only and limited to authorized source/configuration review or already supplied redacted observations. State-changing checks, if required, are P06 only, with explicit written authorization, isolation, owner review and cleanup obligations. No live exploitation, credential reuse, real user data or destructive activity is authorized by this playbook.

## Security Controls

Server-side recomputation, role-conditioned transitions, single-use tokens, quantity bounds,
idempotency and an audit trail for state changes.

### Domain invariant examples (fictional)

| Domain | Owner-defined rule | Control design | Local regression assertion |
|---|---|---|---|
| Orders | Price computed from approved catalog and discount policy | Server-owned pricing calculation | Expected synthetic total equals committed total |
| Inventory | Reserved quantity cannot exceed available units | Atomic reservation and reconciliation | Quantities remain conserved |
| Entitlement | Grant only valid during its approved lifetime | Server-enforced lifecycle | Expired grant not accepted |
| Approval | Only eligible decision-makers can approve | State transition and role policy | Unauthorized transitions leave state unchanged |
| Refund | Refund amount follows documented ledger rules | Validated ledger operation | Final ledger reconciles with approved adjustment |
| Invitation | One grant maps to intended recipient and use policy | Explicit binding and atomic consumption | Duplicate local event does not create extra grant |

Amounts and identities must be synthetic. Review the final domain state and audit records, not just response status. The existence of an idempotency key does not prove these invariants.

## Evidence Requirements

Show expected state, submitted difference, resulting state and the rule that should have
rejected it. Quantify from owned fixtures.

### Control-assurance interpretation

An HTTP rejection or UI error does not establish that asynchronous effects were rolled back. The owner should supply the intended invariant and final synthetic state. Distinguish accepted requests, durable commitment, reconciliation and legitimate compensation. See zs.ref.controls.lifecycle and `zs.ref.controls.evidence`. These references do not authorize overcoming protections. In legacy lookup tables, a kill criterion is only valid with independent evidence of the assessed hypothesis; a blocked or identical response alone is inconclusive.

## False Positive

A discount legitimately available to the role, a staged workflow that defers validation, or
an internal tool with broader permissions by design.

## False Negative

Validation may occur asynchronously; a rejected UI may still have persisted server state.

## Impact Analysis

State money, entitlement or integrity impact with the exact amount and affected role.

## Lab Case Studies

- Price field changed on an owned order while server total stayed correct: no finding.
- Coupon replayed on two owned orders with no idempotency: business logic flaw.
- Approval step skipped by direct request: workflow bypass.

## Remediation

Enforce invariants in the domain service and derive all client values from server state.

## Regression Testing

Replay each transition after the fix and confirm rejected values are not persisted.

### Remediation tradeoffs and evidence

If an invented order fixture computes a different total from an independently specified owner rule, first verify rounding and permitted adjustments. A mismatch without the authoritative rule is inconclusive. If the mismatch violates a confirmed invariant, move the decision to the authoritative service and use transactional tests for all legitimate paths, including retries and cancellations. Preserve audit trails for financial changes. Do not use real purchases or irreversible side effects to gather evidence.

Reference: [OWASP ASVS 5.0.0](https://asvs.owasp.org/downloads/) as a requirements framework; the application's approved business policy remains the primary authority for domain invariants.

## References

OWASP ASVS, MITRE CWE, `zs.ref.foundations.invariants`.

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Price or quantity tampering | Price, quantity, discount field in request | Money: server trusts client amount | Compare displayed total with server-side total using owned test order | Server recomputes and rejects mismatch |
| Coupon or credit reuse | Redeem or apply endpoint | Money: single-use value reused | Inspect single-use semantics from owned test account | Atomic single-use invariant independently verified |
| Workflow step skip | Multi-step checkout or approval | Authorization: later step reached without earlier one | Navigate steps with owned test account | Each step validates prior state |
| Negative or fractional value | Numeric field accepting unusual values | Integrity: value breaks invariant | Review owner-supplied local validation fixtures | Authoritative domain policy and committed-state regression establish allowed handling |

Avoid destructive concurrency or real financial transactions. Quantify impact from a
controlled test fixture, never from production data.
