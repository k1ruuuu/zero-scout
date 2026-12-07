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

| Surface type | Candidate classes | Playbook |
|---|---|---|
| `path`, `api_route`, `parameter` | IDOR/BOLA, auth bypass, injection, XSS, CSRF, logic abuse | `zs.ref.vuln.web` |
| `http_method` | Verb tampering, CSRF via GET, missing method guard | `zs.ref.vuln.web` |
| `role` | Broken object/function-level authorization, privilege escalation | `zs.ref.vuln.web` |
| `host`, `port`, `service` | Exposed service, default config, protocol weakness, version exposure | `zs.ref.vuln.network` |
| `mobile_surface` | Exported component, deep-link abuse, insecure storage, bundle secret | `zs.ref.vuln.mobile` |
| `iot_surface` | Unauthenticated interface, local API abuse, firmware/config exposure | `zs.ref.vuln.iot` |
| `websocket` | Origin validation, per-message authorization, channel enumeration | `zs.ref.vuln.web` |
| `file` | Source artifact, build config, secret disclosure | `zs.ref.vuln.web` |

## Boundary categories

Every candidate must name the boundary it would cross:

| Boundary | Question |
|---|---|
| Authentication | Can an unauthenticated actor reach an authenticated action? |
| Authorization | Can user A act on user B's object or function? |
| Tenant isolation | Can one organization read another's data? |
| Integrity | Can untrusted input change server-side state or logic? |
| Availability | Can a bounded input cause disproportionate resource use? |
| Money | Can a price, balance, or entitlement change without authorization? |

## Selection rules

- Map from an observed surface, not from a CVE list.
- Prefer classes whose proof requires only read-only observation.
- A class without a named boundary is not a candidate.
- One surface may produce several hypotheses; each gets its own candidate ID.
- Record the primary domain (`web`, `network`, `mobile`, `iot`) in the candidate.

Class detail lives in the four playbooks. Phase P06 owns proof of impact.

For design, code and configuration review across all domains, use `zs.ref.vuln.defensive-review`.
