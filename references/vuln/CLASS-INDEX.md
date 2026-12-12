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

Use these topic references for owner-supplied policy, evidence and remediation review only. The source taxonomies are control/risk mappings, not new canonical vulnerability classes. Every study has a documented public case and targets Level 4; independent technical review is outstanding. Choose a single relevant reference; no additional testing or tool execution is authorized.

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

## CWE-focused study catalog

Use for conceptual classification, local evidence interpretation and remediation. The referenced CWE IDs are educational labels, not automatic vulnerability mappings. Choose the most specific supported mapping after independent review. No new live-testing or execution capabilities are introduced.

### Input and numeric validation

- CWE-1284: Quantity validation — `zs.ref.vuln.cwe.1284`
- CWE-1285: Index, position and offset validation — `zs.ref.vuln.cwe.1285`
- CWE-1286: Syntactic input validation — `zs.ref.vuln.cwe.1286`
- CWE-1287: Input type validation — `zs.ref.vuln.cwe.1287`
- CWE-1288: Cross-field input consistency — `zs.ref.vuln.cwe.1288`
- CWE-129: Array index validation — `zs.ref.vuln.cwe.129`
- CWE-190: Integer overflow and wraparound — `zs.ref.vuln.cwe.190`
- CWE-191: Integer underflow — `zs.ref.vuln.cwe.191`
- CWE-681: Incorrect numeric conversion — `zs.ref.vuln.cwe.681`
- CWE-704: Incorrect type conversion or cast — `zs.ref.vuln.cwe.704`

### Memory and resource safety

- CWE-125: Out-of-bounds read — `zs.ref.vuln.cwe.125`
- CWE-787: Out-of-bounds write — `zs.ref.vuln.cwe.787`
- CWE-416: Use after free — `zs.ref.vuln.cwe.416`
- CWE-415: Double free — `zs.ref.vuln.cwe.415`
- CWE-476: Null pointer dereference — `zs.ref.vuln.cwe.476`
- CWE-401: Memory not released after effective lifetime — `zs.ref.vuln.cwe.401`
- CWE-404: Improper resource shutdown or release — `zs.ref.vuln.cwe.404`
- CWE-772: Missing resource release — `zs.ref.vuln.cwe.772`
- CWE-789: Excessive memory allocation size — `zs.ref.vuln.cwe.789`
- CWE-131: Incorrect buffer size calculation — `zs.ref.vuln.cwe.131`

### Authentication and session lifecycle

- CWE-307: Excessive authentication attempts — `zs.ref.vuln.cwe.307`
- CWE-521: Weak password requirements — `zs.ref.vuln.cwe.521`
- CWE-522: Insufficient credential protection — `zs.ref.vuln.cwe.522`
- CWE-640: Weak password recovery — `zs.ref.vuln.cwe.640`
- CWE-798: Hard-coded credentials — `zs.ref.vuln.cwe.798`
- CWE-384: Session fixation — `zs.ref.vuln.cwe.384`
- CWE-1463: Insufficient session timeout value — `zs.ref.vuln.cwe.1463`
- CWE-1464: Improper session invalidation — `zs.ref.vuln.cwe.1464`
- CWE-620: Unverified password change — `zs.ref.vuln.cwe.620`
- CWE-294: Authentication replay resistance — `zs.ref.vuln.cwe.294`

### Permission and privilege governance

- CWE-732: Incorrect critical resource permissions — `zs.ref.vuln.cwe.732`
- CWE-276: Incorrect default installed file permissions — `zs.ref.vuln.cwe.276`
- CWE-250: Unnecessary execution privileges — `zs.ref.vuln.cwe.250`
- CWE-266: Incorrect privilege assignment — `zs.ref.vuln.cwe.266`
- CWE-267: Unsafe privilege definition — `zs.ref.vuln.cwe.267`
- CWE-270: Privilege context switching error — `zs.ref.vuln.cwe.270`
- CWE-281: Improper preservation of permissions — `zs.ref.vuln.cwe.281`
- CWE-282: Improper ownership management — `zs.ref.vuln.cwe.282`
- CWE-283: Unverified ownership — `zs.ref.vuln.cwe.283`
- CWE-269: Improper privilege management — `zs.ref.vuln.cwe.269`

### Information handling and privacy

- CWE-359: Unauthorized private personal information exposure — `zs.ref.vuln.cwe.359`
- CWE-312: Cleartext sensitive data storage — `zs.ref.vuln.cwe.312`
- CWE-319: Cleartext sensitive data transmission — `zs.ref.vuln.cwe.319`
- CWE-226: Sensitive information retained before resource reuse — `zs.ref.vuln.cwe.226`
- CWE-212: Inadequate removal of sensitive information — `zs.ref.vuln.cwe.212`
- CWE-214: Visible sensitive process invocation metadata — `zs.ref.vuln.cwe.214`
- CWE-497: Sensitive system information exposure — `zs.ref.vuln.cwe.497`
- CWE-528: Unauthorized core dump exposure — `zs.ref.vuln.cwe.528`
- CWE-530: Unauthorized backup exposure — `zs.ref.vuln.cwe.530`
- CWE-1230: Sensitive metadata exposure — `zs.ref.vuln.cwe.1230`

### Cryptography and trust

- CWE-327: Broken or risky cryptographic algorithm — `zs.ref.vuln.cwe.327`
- CWE-326: Inadequate encryption strength — `zs.ref.vuln.cwe.326`
- CWE-338: Cryptographically weak PRNG — `zs.ref.vuln.cwe.338`
- CWE-329: Predictable IV with CBC mode — `zs.ref.vuln.cwe.329`
- CWE-323: Nonce and key pair reuse — `zs.ref.vuln.cwe.323`
- CWE-321: Hard-coded cryptographic key — `zs.ref.vuln.cwe.321`
- CWE-324: Key use beyond expiration — `zs.ref.vuln.cwe.324`
- CWE-347: Improper cryptographic signature verification — `zs.ref.vuln.cwe.347`
- CWE-354: Incorrect integrity-check validation — `zs.ref.vuln.cwe.354`
- CWE-916: Insufficient password-hashing work factor — `zs.ref.vuln.cwe.916`

### Concurrency and failure lifecycle

- CWE-367: Time-of-check time-of-use race — `zs.ref.vuln.cwe.367`
- CWE-667: Improper locking — `zs.ref.vuln.cwe.667`
- CWE-833: Deadlock — `zs.ref.vuln.cwe.833`
- CWE-820: Missing synchronization — `zs.ref.vuln.cwe.820`
- CWE-821: Incorrect synchronization — `zs.ref.vuln.cwe.821`
- CWE-460: Improper cleanup on exception — `zs.ref.vuln.cwe.460`
- CWE-459: Incomplete cleanup — `zs.ref.vuln.cwe.459`
- CWE-754: Improper exceptional-condition check — `zs.ref.vuln.cwe.754`
- CWE-755: Improper exceptional-condition handling — `zs.ref.vuln.cwe.755`
- CWE-390: Detected error without action — `zs.ref.vuln.cwe.390`

### Supply chain and secure configuration

- CWE-494: Downloaded code integrity and origin — `zs.ref.vuln.cwe.494`
- CWE-829: Functionality from an untrusted control sphere — `zs.ref.vuln.cwe.829`
- CWE-1104: Unmaintained third-party component — `zs.ref.vuln.cwe.1104`
- CWE-1329: Component without update capability — `zs.ref.vuln.cwe.1329`
- CWE-1357: Insufficiently trustworthy component — `zs.ref.vuln.cwe.1357`
- CWE-1395: Dependency with known vulnerability — `zs.ref.vuln.cwe.1395`
- CWE-1188: Insecure resource default initialization — `zs.ref.vuln.cwe.1188`
- CWE-489: Active debug code in release — `zs.ref.vuln.cwe.489`
- CWE-15: External control of configuration settings — `zs.ref.vuln.cwe.15`
- CWE-547: Hard-coded security-relevant constants — `zs.ref.vuln.cwe.547`
