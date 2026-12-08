---
id: zs.ref.vuln.authz-idor
name: authorization-idor-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# Authorization and IDOR Playbook

## Overview

Authorization findings occur when a principal reaches an object or function the design says
it may not. IDOR, BOLA and broken access control are related terms, not identical classes.

## Security Model

Separate authentication (who) from authorization (what). Model RBAC, ABAC, relationship-based
access, object ownership, delegated permissions, field-level authorization and inheritance.

## Technical Background

Checks may live in routing middleware, controller, service, query layer or object mapper.
A check in one layer does not guarantee coverage in another. Direct object references and
function routes fail differently.

## Classification

CL-AUTHZ-OBJECT (CWE-639) and CL-AUTHZ-FUNCTION (CWE-862/CWE-863) in
`zs.ref.taxonomy.registry`. Alias names route via `zs.ref.taxonomy.aliases`.

## Root Cause

Ownership inferred from a client-supplied ID, missing policy check on a function, or an
inherited permission that should not apply to the current role or tenant.

## Preconditions

Two owned identities or tenants, in-scope object IDs, clean sessions and a documented
expected permission model.

## Security Controls

Server-side object ownership checks, centralized policy decision points, field-level
authorization, deny-by-default inheritance and tenant scoping in the query layer.

## Evidence Requirements

Compare the same request under A and B. Show the object B owns, A's response, and the
policy that should have denied A. Write impact needs P06 tier 2 with an isolation_ref.

## False Positive

A permission explicitly granted to A by configuration; a shared object intentionally visible
to both owned accounts; an error message that only reveals an ID.

## False Negative

Authorization may be enforced in a shared helper not visible in the searched file; a field
may be filtered from the response while still mutable.

## Impact Analysis

State which object or function, which unauthorized principal, and what data or state changed.
Distinguish read from write.

## Lab Case Studies

- Object ID changed between owned accounts: B's record returned to A.
- Admin route requested by owned low-privilege account: function-level bypass.
- Shared tenant flag grants field access to the wrong role: inheritance failure.

## Remediation

Move decisions to a centralized policy layer and scope every query by the authenticated owner.

## Regression Testing

Replay both identities after the fix and test each related route that shares the helper.

## References

OWASP ASVS, OWASP API Security, MITRE CWE; see `zs.ref.taxonomy.cwe`.

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Object-level IDOR | Object ID in path, query or body | Authorization: user A reads/writes user B object | Compare owned test accounts A and B on the same object ID | Both accounts only see their own objects |
| Function-level bypass | Admin or internal route | Authorization: low-privilege role reaches privileged action | Request route as owned low-privilege account | Denied consistently |
| Tenant isolation gap | Tenant ID or organization header | Tenant: cross-organization data returned | Use two owned test tenants | Server scopes query to authenticated tenant |
| Mass assignment | Extra fields accepted on profile or order | Integrity: client sets privileged field | Submit inert extra field on owned account | Server ignores or rejects unknown fields |

Record both sides of every comparison. Write impact requires PoC tier 2 with an
`isolation_ref` per `zs.rules.poc-discipline`.
