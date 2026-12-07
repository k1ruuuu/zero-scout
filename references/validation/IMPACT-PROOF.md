---
id: zs.ref.validation.impact
name: impact-proof
version: 0.1.0
canonical_source: true
---

# Impact Proof

Impact is what changes for the owner or another user. It is stated in observed facts.

## Prove the boundary

Use the boundary categories in `zs.ref.vuln.index`:

- Authentication — unauthenticated actor reaches an authenticated action.
- Authorization — one user acts on another user's object or function.
- Tenant isolation — one organization reads another's data.
- Integrity — untrusted input changes server-side state or logic.
- Availability — bounded input causes disproportionate resource use.
- Money — price, balance, or entitlement changes without authorization.

Name the boundary before describing the technique.

## Proof requirements

- Two owned test identities when the impact crosses users.
- A before/after observation showing what changed.
- Server-side evidence where possible; client-only behavior alone is weak.
- Quantification where meaningful: number of records, affected roles, amount, scope of hosts.
- A clean-state reproduction recorded twice.

## Writing discipline

- Say what happened, not what could happen.
- Do not use "could potentially" for an unobserved impact.
- Do not substitute a CVE, tool label, or severity default for evidence.
- If a chain is required, show every link including the final one.
- If the impact cannot be demonstrated, the validation fails.

Severity follows the impact statement in `zs.core`; this reference does not define a
separate severity scale.
