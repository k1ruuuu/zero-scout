---
id: zs.ref.vuln.business-logic
name: business-logic-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# Business Logic Playbook

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Price or quantity tampering | Price, quantity, discount field in request | Money: server trusts client amount | Compare displayed total with server-side total using owned test order | Server recomputes and rejects mismatch |
| Coupon or credit reuse | Redeem or apply endpoint | Money: single-use value reused | Inspect single-use semantics from owned test account | Idempotency key blocks second use |
| Workflow step skip | Multi-step checkout or approval | Authorization: later step reached without earlier one | Navigate steps with owned test account | Each step validates prior state |
| Negative or fractional value | Numeric field accepting unusual values | Integrity: value breaks invariant | Submit inert boundary values to owned test record | Server clamps and validates |

Avoid destructive concurrency or real financial transactions. Quantify impact from a
controlled test fixture, never from production data.
