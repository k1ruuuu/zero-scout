---
id: zs.ref.vuln.index
name: vulnerability-class-index
version: 0.1.0
canonical_source: true
---

# Vulnerability Class Index

This index routes a P03 surface to candidate classes. It does not decide whether a
vulnerability exists.

## Routing by surface type

| Surface type | Candidate classes | Entry playbook | Deep dive |
|---|---|---|---|
| `path`, `api_route`, `parameter` | IDOR/BOLA, auth bypass, injection, XSS, CSRF, logic abuse | `zs.ref.vuln.web` | `zs.ref.vuln.authz-idor`, `zs.ref.vuln.api`, `zs.ref.vuln.business-logic` |
| `http_method` | Verb tampering, CSRF via GET, missing method guard | `zs.ref.vuln.web` | `zs.ref.vuln.api`, `zs.ref.vuln.auth-session` |
| `role` | Broken object/function-level authorization, privilege escalation | `zs.ref.vuln.web` | `zs.ref.vuln.authz-idor`, `zs.ref.vuln.auth-session` |
| `host`, `port`, `service` | Exposed service, default config, protocol weakness, version exposure | `zs.ref.vuln.network` | `zs.ref.vuln.cloud`, `zs.ref.vuln.nday` |
| `mobile_surface` | Exported component, deep-link abuse, insecure storage, bundle secret | `zs.ref.vuln.mobile` | `zs.ref.vuln.auth-session`, `zs.ref.vuln.crypto` |
| `iot_surface` | Unauthenticated interface, local API abuse, firmware/config exposure | `zs.ref.vuln.iot` | `zs.ref.vuln.nday`, `zs.ref.vuln.crypto` |
| `websocket` | Origin validation, per-message authorization, channel enumeration | `zs.ref.vuln.api` | `zs.ref.vuln.auth-session` |
| `file` | Source artifact, build config, secret disclosure | `zs.ref.vuln.web` | `zs.ref.vuln.supply-chain` |
| `dependency`, `ci_config` | Dependency confusion, mutable build reference, artifact leak | `zs.ref.vuln.supply-chain` | `zs.ref.vuln.nday` |
| `token`, `cookie`, `nonce` | Signature, nonce, key lifecycle failure | `zs.ref.vuln.crypto` | `zs.ref.vuln.auth-session` |
| `queue`, `coupon`, `balance` | Double-spend, idempotency, transaction isolation | `zs.ref.vuln.race` | `zs.ref.vuln.business-logic` |
| `xml` | XML parser configuration | `zs.ref.vuln.xxe` | `zs.ref.vuln.web` |
| `serialized_cookie` | Object serialization policy | `zs.ref.vuln.deserialization` | `zs.ref.vuln.web` |

## Boundary categories

Every candidate must name the boundary it would cross:

| Boundary | Question |
|---|---|
| Authentication | Can an unauthenticated actor reach an authenticated action? |
| Authorization | Can user A act on user B's object or function? |
| Tenant isolation | Can one organization read another's data? |
| Confidentiality | Can protected information be read by an unintended principal? |
| Physical safety | Does the device preserve its safety invariant? |
| Integrity | Can untrusted input change server-side state or logic? |
| Availability | Can a bounded input cause disproportionate resource use? |
| Money | Can a price, balance, or entitlement change without authorization? |

## Selection rules

- Map from an observed surface, not from a CVE list.
- Prefer classes whose proof requires only read-only observation.
- A class without a named boundary is not a candidate.
- One surface may produce several hypotheses; each gets its own candidate ID.
- Record the primary domain (`web`, `network`, `mobile`, `iot`) in the candidate.

Use the entry playbook for initial routing, then load the deep dive only when the
hypothesis needs mechanism-level reasoning. Classification names and aliases are governed
by `zs.ref.taxonomy.registry` and `zs.ref.taxonomy.aliases`; a shared CWE does not make two
classes identical. Phase P06 owns proof of impact. CL-UNCLASSIFIED is a review placeholder, not a confirmed vulnerability; keep it a hypothesis or killed record until a human reviewer assigns a concrete class. Advisory publication status is not a class.

## Additional defensive assurance topics

The reference index lists 80 CWE-oriented and 50 domain-specific assurance playbooks. These are on-demand supporting references for owner-supplied control evidence and remediation, not new executable workflows or automatic vulnerability classifications. Individual mappings and Level 4 ratings require review.
