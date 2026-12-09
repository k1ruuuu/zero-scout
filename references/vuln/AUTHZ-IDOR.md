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

### Policy semantics and enforcement placement

Express authorization as a decision over subject, resource, action and context. The owner should define the source of each attribute, especially tenant, membership and resource ownership. An RBAC role may permit a category of operation while a relationship or attribute limits which resources are eligible. Inheritance must be explicit: organization membership, project sharing, delegation and temporary access are not interchangeable.

A policy enforcement point obtains a decision from a local or central policy decision component. The application must bind that decision to the actual operation and resource. Data filtering, object retrieval, field selection, bulk operations and asynchronous tasks may have different enforcement points. A decision cached for efficiency must be invalidated according to the membership and revocation policy. Default deny is preferable for unknown subjects, actions or resources.

Separate field-level access from object access and mass assignment from general input validation. A legitimate collaborator can have limited field visibility or edit permissions. Administrative cross-tenant access may be intentional, narrowly scoped and audited. Never infer policy from a naming convention or HTTP status alone.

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

### Synthetic authorization matrix

| Context | Intended read | Intended edit | Review condition |
|---|---|---|---|
| Owner | Yes | Yes, permitted fields | Positive control |
| Read-only collaborator | Yes | No | Permission scope preserved |
| Unrelated member | No | No | Object isolation |
| Member of another tenant | No | No | Tenant isolation |
| Expired grant | No | No | Revocation effective under owner policy |
| Service identity | As explicitly granted | As explicitly granted | Workload privilege is not user privilege |

The matrix is a fictitious example; substitute owner-approved policy rather than assuming these defaults. Review local policy test outputs for both decisions and resulting data scope. A status difference is not necessarily an authorization failure; a successful response can still contain only permitted public data. Evidence should record a policy revision and synthetic resource identity, not real customer information.

## Evidence Requirements

Compare the same request under A and B. Show the object B owns, A's response, and the
policy that should have denied A. Write impact needs P06 tier 2 with an isolation_ref.

### Control-assurance interpretation

A denied edge operation is distinct from the application's object or field authorization. Require owner-approved relationship and role policy; an authorized collaborator is not an authorization violation. Limit the judgment to the evidence's scope. See zs.ref.controls.platform and `zs.ref.controls.evidence`. These references do not authorize overcoming protections. In legacy lookup tables, a kill criterion is only valid with independent evidence of the assessed hypothesis; a blocked or identical response alone is inconclusive.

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

Move decisions to a centralized policy layer and scope data access by the authorized subject, resource, action and applicable sharing policy.

## Regression Testing

Replay both identities after the fix and test each related route that shares the helper.

### Remediation design and tradeoffs

Central policies improve consistency but can introduce availability dependencies and stale decisions. Fail-closed behavior for sensitive operations and documented cache invalidation should be explicit. Database tenant predicates or row-level security can provide defense in depth, but application authorization remains necessary for operation-specific decisions. Prefer reusable policy tests with positive and negative fixtures over route-specific patches that hide symptoms. Verify asynchronous work uses an appropriate service authority and cannot accidentally inherit an unrelated user's context.

Reference: [OWASP ASVS 5.0.0](https://asvs.owasp.org/downloads/) and [OWASP API Security Top 10 2023](https://owasp.org/projects/api-security-project/), particularly API1, API3 and API5 as risk categories rather than proof of noncompliance.

## References

OWASP ASVS, OWASP API Security, MITRE CWE; see `zs.ref.taxonomy.cwe`.

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Object-level IDOR | Object ID in path, query or body | Authorization: user A reads/writes user B object | Compare owned test accounts A and B on the same object ID | Both accounts only see their own objects |
| Function-level bypass | Admin or internal route | Authorization: low-privilege role reaches privileged action | Request route as owned low-privilege account | Owner-approved policy and effective enforcement are independently established for the assessed context; denial alone is inconclusive |
| Tenant isolation gap | Tenant ID or organization header | Tenant: cross-organization data returned | Use two owned test tenants | Server scopes query to authenticated tenant |
| Mass assignment | Extra fields accepted on profile or order | Integrity: client sets privileged field | Review field allowlist and local synthetic regression fixtures | Server ignores or rejects unknown fields |

Record both sides of every comparison. Write impact requires PoC tier 2 with an
`isolation_ref` per `zs.rules.poc-discipline`.
