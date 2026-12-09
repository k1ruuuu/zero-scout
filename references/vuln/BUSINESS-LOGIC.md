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

### Advanced mechanism and trust model

Define an owner-approved business state machine, not just technical request validation. Each transition has a subject, source state, precondition, permitted changes, side effects and audit record. Invariants include conservation of value, allowed entitlement states, and separation of duties. A legitimate override or exception can be authorized even if it violates an ordinary user's workflow; document exception policy and approval evidence.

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

### Advanced control assurance

| Control area | Design invariant and rationale | Defensive verification evidence |
|---|---|---|
| Price, quantity and currency | Server-owned pricing, currency precision, rounding and tax rules determine accepted totals; representation and authorization are separate. | Use local synthetic order tests with known expected totals and permitted discounts. |
| Entitlement lifecycle | Grants, renewals, revocation and expiry follow approved product policy. Separate eligibility from activation and actual access. | Review synthetic state transition tables and fixed-clock tests. |
| Approval and separation of duties | Define which actor can propose, approve, cancel or finalize, including exceptional administrative actions. | Review local permission/state fixtures and audit records for documented allowed/denied actions. |
| Idempotency and accounting | An operation's final effects must match its identity and transaction semantics. A response alone is not sufficient. | Use deterministic local ledger fixtures and reconcile final committed effects. |
| Validation of limits | Numeric syntax, type, range and semantic limits are distinct. Rounding and unit conversion should be intentional and consistent. | Review local boundary-value tests supplied by developers without sending live transactions. |
| External workflow consistency | When services cannot share a transaction, define reconciliation, compensating action and durable audit responsibilities. | Review mocked service outcomes and synthetic reconciliation results, including intended retries. |

## Evidence Requirements

Show expected state, submitted difference, resulting state and the rule that should have
rejected it. Quantify from owned fixtures.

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

### Worked assurance case

A fictitious billing policy permits a support supervisor to approve a documented goodwill credit. The fixture includes the authorization record and audit event, so the credit is expected, not a pricing flaw. A local order fixture with a mismatch between server-approved price and recorded ledger total supports a control defect in that fixture; deployment impact requires independent evidence.

**Decision rule:** distinguish a documented control defect, expected behavior, insufficient evidence and a confirmed defect in a synthetic fixture. Never infer production impact from the fixture alone.

## Remediation

Enforce invariants in the domain service and derive all client values from server state.

## Regression Testing

Replay each transition after the fix and confirm rejected values are not persisted.

### Acceptance and regression contract

Preserve positive and negative local controls; record version, policy identifier, fixture provenance, expected result, actual result and remaining coverage gaps. A passing test covers only its stated invariant. P04 remains read-only; changes to real deployments require separate owner authorization and rollback.

## References

[OWASP ASVS 5.0.0](https://asvs.owasp.org/downloads/), [OWASP API Security 2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/) API6 is a related risk category. Business invariants must come from the system owner.


OWASP ASVS, MITRE CWE, `zs.ref.foundations.invariants`.

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Price or quantity tampering | Price, quantity, discount field in request | Money: server trusts client amount | Compare displayed total with server-side total using owned test order | Server recomputes and rejects mismatch |
| Coupon or credit reuse | Redeem or apply endpoint | Money: single-use value reused | Inspect single-use semantics from owned test account | Atomic single-use invariant independently verified |
| Workflow step skip | Multi-step checkout or approval | Authorization: later step reached without earlier one | Navigate steps with owned test account | Each step validates prior state |
| Negative or fractional value | Numeric field accepting unusual values | Integrity: value breaks invariant | Review owner-supplied local validation fixtures | Server clamps and validates |

Avoid destructive concurrency or real financial transactions. Quantify impact from a
controlled test fixture, never from production data.
