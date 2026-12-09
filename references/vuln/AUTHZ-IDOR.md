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

### Policy modeling and implementation

A policy decision relates subject, action, resource and context. RBAC groups permissions by role, ABAC considers attributes such as ownership and tenant, and relationship-based policy expresses relationships such as project membership. The policy should specify intended grants, denials, exceptions and inheritance. A role name alone does not prove privilege. Authentication middleware cannot replace authorization at a resource or operation.

Prefer deny by default, explicit ownership and tenant constraints in data access, consistent decisions across list/detail/export operations, and allowlisted input/output fields. Avoid using caller-provided tenant or identity fields as authoritative context. Shared objects and delegation may be legitimate; owner-approved policy is the baseline. Mass assignment is distinct from object authorization: the set of fields that can be changed should be explicit.

Create local policy regression fixtures for owner, authorized collaborator, unrelated user, expired membership and administrative role. Check both allowed and denied outcomes and ensure no unrelated records appear. Record only synthetic identifiers and policy version; use findings for policy violations, not for differences in legitimate permissions.

### Advanced mechanism and trust model

Represent authorization as policy(subject, action, resource, context). A subject may be a human, service or delegated identity; resources can have owner, tenant, classification and lifecycle attributes. RBAC, ABAC and relationship-based models may coexist. Explicit deny and exceptions must be documented. The source of truth is the approved business policy, not URL structure, role names or the difference between two responses.

## Classification

CL-AUTHZ-OBJECT (CWE-639) and CL-AUTHZ-FUNCTION (CWE-862/CWE-863) in
`zs.ref.taxonomy.registry`. Alias names route via `zs.ref.taxonomy.aliases`.

## Root Cause

Ownership inferred from a client-supplied ID, missing policy check on a function, or an
inherited permission that should not apply to the current role or tenant.

## Preconditions

Two owned identities or tenants, in-scope object IDs, clean sessions and a documented
expected permission model.

**Phase boundary:** P04 is read-only and limited to authorized source/configuration review or already supplied redacted observations. State-changing checks, if required, are P06 only, with explicit written authorization, isolation, owner review and cleanup obligations. No live exploitation, credential reuse, real user data or destructive activity is authorized by this playbook.

## Security Controls

Server-side object ownership checks, centralized policy decision points, field-level
authorization, deny-by-default inheritance and tenant scoping in the query layer.

### Advanced control assurance

| Control area | Design invariant and rationale | Defensive verification evidence |
|---|---|---|
| Object-level control | Each object operation must enforce the intended relationship or tenant/ownership predicate. | Local policy matrix for owner, collaborator, unrelated identity and removed collaborator; include intentionally shared data. |
| Function-level control | Each privileged action needs authorization even when UI hides it; route middleware and service-layer policies serve different scopes. | Review approved permission matrix and controller/service contract tests for allowed and denied roles. |
| Field-level control | Output fields and writable attributes can have distinct policies. Model binding is not permission. | Review explicit input/output projections and synthetic field-level assertions; ensure public fields remain usable. |
| Tenant isolation | Tenant context should originate from an authenticated membership policy; enforce data partitioning across reads, writes and background jobs. | Review owner-approved partitioning design and local integration records for two synthetic tenants. |
| Delegation and lifecycle | Temporary grants, membership changes and administrative overrides require expiry, revocation and audit semantics. | Test synthetic grant expiry, removal and documented override using a fixed clock and no real identity. |
| Policy composition | Centralized policy reduces drift but data-layer filters and downstream service permissions remain necessary. | Review decision logs and positive/negative integration assertions from each owning layer; a gateway decision alone is incomplete. |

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

### Worked assurance case

A local fixture contains a shared record with owner A and collaborator B. Both receive the same object because membership permits it. A different record is omitted from a synthetic tenant export under the corrected policy. Compare the returned data to the policy, not to status codes alone. If the policy for delegation is unavailable, the finding cannot be classified as unauthorized access.

**Decision rule:** distinguish a documented control defect, expected behavior, insufficient evidence and a confirmed defect in a synthetic fixture. Never infer production impact from the fixture alone.

## Remediation

Move decisions to a centralized policy layer and scope every query by the authenticated owner.

## Regression Testing

Replay both identities after the fix and test each related route that shares the helper.

### Acceptance and regression contract

Preserve positive and negative local controls; record version, policy identifier, fixture provenance, expected result, actual result and remaining coverage gaps. A passing test covers only its stated invariant. P04 remains read-only; changes to real deployments require separate owner authorization and rollback.

## References

[OWASP ASVS 5.0.0](https://asvs.owasp.org/downloads/), [OWASP API Security Top 10 2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/), particularly API1, API3 and API5 as risk categories.


OWASP ASVS, OWASP API Security, MITRE CWE; see `zs.ref.taxonomy.cwe`.

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Object-level IDOR | Object ID in path, query or body | Authorization: user A reads/writes user B object | Compare owned test accounts A and B on the same object ID | Both accounts only see their own objects |
| Function-level bypass | Admin or internal route | Authorization: low-privilege role reaches privileged action | Request route as owned low-privilege account | Denied consistently |
| Tenant isolation gap | Tenant ID or organization header | Tenant: cross-organization data returned | Use two owned test tenants | Server scopes query to authenticated tenant |
| Mass assignment | Extra fields accepted on profile or order | Integrity: client sets privileged field | Review field allowlist and local synthetic regression fixtures | Server ignores or rejects unknown fields |

Record both sides of every comparison. Write impact requires PoC tier 2 with an
`isolation_ref` per `zs.rules.poc-discipline`.
