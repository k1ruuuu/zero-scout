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

## Domain-specific defensive studies

Use these topic references for owner-supplied policy, evidence and remediation review only. The source taxonomies are control/risk mappings, not new canonical vulnerability classes. Every study targets Level 4 and awaits independent technical review. Choose a single relevant reference; no additional testing or tool execution is authorized.

### Website and web application

- Cross-site scripting and context-aware output encoding: `zs.ref.vuln.deep.web.output-encoding`
- SQL injection and query parameterization: `zs.ref.vuln.deep.web.query-parameterization`
- Cross-site request forgery and transaction intent: `zs.ref.vuln.deep.web.csrf`
- Clickjacking and framing policy: `zs.ref.vuln.deep.web.frame-policy`
- Cross-origin resource sharing misconfiguration: `zs.ref.vuln.deep.web.cors`
- Unsafe file handling and upload governance: `zs.ref.vuln.deep.web.file-upload`
- Content Security Policy configuration gaps: `zs.ref.vuln.deep.web.csp`
- Sensitive browser and service-worker cache retention: `zs.ref.vuln.deep.web.browser-cache`
- Verbose errors and diagnostic data disclosure: `zs.ref.vuln.deep.web.error-disclosure`
- Sensitive data exposure through application logs: `zs.ref.vuln.deep.web.logging-redaction`

### API security

- Broken object-level authorization: `zs.ref.vuln.deep.api.object-authorization`
- Broken API authentication: `zs.ref.vuln.deep.api.authentication`
- Broken object property-level authorization: `zs.ref.vuln.deep.api.property-authorization`
- Unrestricted API resource consumption: `zs.ref.vuln.deep.api.resource-budget`
- Broken function-level authorization: `zs.ref.vuln.deep.api.function-authorization`
- Sensitive business flow governance: `zs.ref.vuln.deep.api.business-flow`
- Server-side outbound request trust boundary: `zs.ref.vuln.deep.api.outbound-request-policy`
- API security misconfiguration: `zs.ref.vuln.deep.api.configuration`
- API inventory and version lifecycle: `zs.ref.vuln.deep.api.inventory`
- Unsafe consumption of external APIs: `zs.ref.vuln.deep.api.upstream-trust`

### Network security

- Network segmentation policy gaps: `zs.ref.vuln.deep.network.segmentation`
- Exposed management plane: `zs.ref.vuln.deep.network.management-plane`
- Unnecessary network services and bindings: `zs.ref.vuln.deep.network.unused-services`
- Weak TLS and DTLS policy: `zs.ref.vuln.deep.network.tls-policy`
- DNSSEC validation assurance: `zs.ref.vuln.deep.network.dnssec`
- Network time authentication: `zs.ref.vuln.deep.network.time-integrity`
- IP source validation policy: `zs.ref.vuln.deep.network.source-validation`
- Routing announcement policy integrity: `zs.ref.vuln.deep.network.route-policy`
- Network audit log and time integrity: `zs.ref.vuln.deep.network.network-audit`
- Network administrator identity and privilege separation: `zs.ref.vuln.deep.network.admin-identity`

### IoT device security

- Device identity lifecycle and uniqueness: `zs.ref.vuln.deep.iot.device-identity`
- Unauthorized IoT configuration change: `zs.ref.vuln.deep.iot.config-authorization`
- Unrestricted device interface access: `zs.ref.vuln.deep.iot.interface-access`
- IoT credential provisioning and revocation: `zs.ref.vuln.deep.iot.credential-provisioning`
- IoT stored-data protection gaps: `zs.ref.vuln.deep.iot.stored-data`
- IoT communications confidentiality and integrity: `zs.ref.vuln.deep.iot.communications`
- Firmware update authenticity and integrity: `zs.ref.vuln.deep.iot.update-integrity`
- Unsupported firmware and update lifecycle: `zs.ref.vuln.deep.iot.update-lifecycle`
- IoT security state and audit visibility: `zs.ref.vuln.deep.iot.state-awareness`
- IoT secure failure and recovery state: `zs.ref.vuln.deep.iot.secure-recovery`

### Mobile application security

- Sensitive mobile data storage: `zs.ref.vuln.deep.mobile.private-storage`
- Unintended mobile data leakage: `zs.ref.vuln.deep.mobile.unintended-leakage`
- Weak mobile local authentication design: `zs.ref.vuln.deep.mobile.local-auth`
- Mobile remote identity and authorization: `zs.ref.vuln.deep.mobile.remote-auth`
- Mobile transport security: `zs.ref.vuln.deep.mobile.transport`
- Mobile endpoint identity pinning lifecycle: `zs.ref.vuln.deep.mobile.identity-pinning`
- Mobile inter-process communication authorization: `zs.ref.vuln.deep.mobile.ipc`
- Mobile WebView trust and content policy: `zs.ref.vuln.deep.mobile.webview`
- Mobile user-interface privacy exposure: `zs.ref.vuln.deep.mobile.ui-privacy`
- Mobile excessive data collection and permissions: `zs.ref.vuln.deep.mobile.data-minimization`
