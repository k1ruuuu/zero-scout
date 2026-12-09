---
id: zs.ref.vuln.web
name: web-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# Web Application Playbook

## Overview

Web vulnerabilities arise when a browser-facing component trusts input that crosses a
boundary it was supposed to validate. This playbook is an entry point; load a deep-dive
playbook when the mechanism matters.

## Security Model

The server holds assets (sessions, tenant data, money, files). The browser is an untrusted
principal even when it belongs to a legitimate user. Trust boundaries exist at routing,
authentication middleware, object lookup, rendering, and outbound fetch.

## Technical Background

Requests pass through proxy, framework routing, middleware, handler, data layer, and
renderer. A control can be enforced at any layer; a mismatch between layers is a common
source of boundary failures. DOM XSS, SSRF, and template injection have different sinks
and therefore different evidence requirements.

### Defensive architecture and control ownership

Separate request parsing from routing, authorization, data access and rendering. The reverse proxy should reject ambiguous framing and the application should consume a consistently normalized request; HTTP/1.1 framing and HTTP/2 translation are deployment properties, not just framework properties. A secure unit test of a handler cannot establish proxy consistency. Maintain supported versions and test rejection of malformed messages in an isolated integration environment.

For OS command execution, the preferred design is a dedicated library rather than an interpreter. If a subprocess is necessary, specify a fixed executable and typed, allowlisted arguments, avoid shell interpretation, and constrain its identity, environment and accessible resources. For templates, keep template source separate from data; HTML encoding and template evaluation are different controls. For JavaScript object merging, validate object shape and avoid inherited properties in security decisions. Use explicit own-property checks, safe merge implementations and supported dependencies. For framework configuration, document production debug settings, trusted proxy boundaries, trusted hosts, allowed origins, session-cookie properties and secret management; compare the deployed effective configuration with the reviewed source.

Treat authentication, authorization and rendering as separate responsibilities. A gateway authentication check does not grant access to a particular object; query ownership and tenant predicates belong in the application. SQL parameters protect values, not arbitrary query structure; allowlist dynamic identifiers. Distinguish URL destination policy from browser-origin policy, and avoid treating a missing header as a demonstrated impact.

See [OWASP Injection Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Injection_Prevention_Cheat_Sheet.html) and RFC 9112 for HTTP message framing.

### Control architecture: parsing, interpretation and trust

Web systems contain several independent interpreters: the HTTP stack, URL parser, database query engine, template engine, browser DOM and sometimes a process launcher. Treat each grammar separately. Validation establishes a permitted data shape; parameter binding preserves data/code separation; contextual output encoding preserves the intended interpretation at a rendering sink. One control is not a universal substitute for another.

HTTP framing must have consistent semantics across ingress, proxy and origin. The owner should document protocol translation, message size limits, supported versions, and handling of invalid or ambiguous messages. Canonicalization must happen before policy decisions, with the same interpretation used for routing and authorization. Do not send ambiguous messages to shared systems as a control check.

Browser protections are also distinct. CSP limits certain execution paths but does not replace contextual output handling. SameSite cookies reduce some cross-site credential flows but do not express application intent. CORS governs cross-origin browser reads rather than server-side authorization. Cache policy must cover private responses and shared intermediaries; disabling application caching does not necessarily change CDN policy.

An outbound fetch feature should apply an explicit destination and resource policy, enforce it consistently throughout the request lifecycle, and use constrained network identity. Process invocation should prefer a library API; a fixed process interface and validated arguments are separate from privilege containment. For object merges, make permitted properties explicit and distinguish own properties from inherited state.

## Classification

Use `zs.ref.taxonomy.registry` for class names and CWE hints. XSS → CWE-79, SSRF → CWE-918,
CSRF → CWE-352, deserialization → CWE-502. A shared CWE does not make two classes identical.

## Root Cause

Missing or inconsistent enforcement at a trust boundary: client-supplied identity used for
authorization, untrusted data treated as code, or server-side fetch destination trusted from
request input.

## Preconditions

In-scope host, owned test accounts, authorization_ref, and a P03 surface map. State-changing
proof requires P06 tier 2 with an isolation_ref; P04 stays read-only.

**Phase boundary:** P04 is read-only and limited to authorized source/configuration review or already supplied redacted observations. State-changing checks, if required, are P06 only, with explicit written authorization, isolation, owner review and cleanup obligations. No live exploitation, credential reuse, real user data or destructive activity is authorized by this playbook.

## Security Controls

Canonical input validation, output encoding by context, CSRF tokens with SameSite cookies,
object-ownership checks in the data layer, fetch allowlists, secure cache keys, and a
Content Security Policy that reduces the impact of injected markup.

### Control verification matrix

| Control family | Expected implementation | Owner-supplied evidence | Independent regression invariant |
|---|---|---|---|
| SQL and NoSQL | Typed query parameters and allowlisted structure | Reviewed query adapter and schema | Valid queries preserve results; unsupported fields rejected |
| XSS and templates | Fixed template source and context-specific output handling | Renderer contract and local DOM test report | Synthetic text stays data across each supported output context |
| CSRF | Intent validation for browser credential flows | Route policy, token lifecycle and cookie configuration | Legitimate action permitted; missing intent denied in local fixture |
| SSRF | Approved destinations and constrained service identity | Effective destination policy and network design | Mock transport receives only policy-approved destinations |
| Path and upload | Confined storage, type and size policy | Storage mapping and access rules | Local fixture cannot address resources outside its allowed root |
| HTTP parsing | Consistent strict parser policy | Proxy/origin configuration and integration report | Invalid messages rejected by owner-maintained local harness |
| Cache and CORS | Explicit origin and sharing policy | Effective CDN and response policy | Private synthetic records never reused across identities |
| Prototype pollution | Explicit schema mapping and own-property decisions | Merge library and data model | Unexpected object properties rejected or ignored without changing policy |
| Process execution | Fixed executable interface and bounded privileges | Process abstraction and deployment identity | Mock launcher receives only approved typed arguments |

Framework variation matters: server-rendered and SPA applications can have different output contexts; reverse proxies and serverless gateways may own different parts of request normalization. Establish the effective deployment topology, not just framework defaults. Evidence of an intentional public response is different from evidence of an unauthorized read.

## Evidence Requirements

Baseline response, one-variable change, both comparison contexts, redacted request/response
pair, and a clean-state repeat. DOM and stored XSS need a control artifact showing the
marker was not present before the change.

### Control-assurance interpretation

The same HTTP refusal may originate from a gateway, WAF or application policy. Require an owner-correlated decision record before attributing the refusal to a particular layer. A verified edge block does not establish that application query binding is correct; assess each control claim separately. See zs.ref.controls.waf and zs.ref.controls.interpretation and `zs.ref.controls.evidence`. These references do not authorize overcoming protections. In legacy lookup tables, a kill criterion is only valid with independent evidence of the assessed hypothesis; a blocked or identical response alone is inconclusive.

## False Positive

A version banner, missing header, reflected string without execution, or callback absence alone does not establish a boundary violation. Confirm the sink and the boundary before reporting.

## False Negative

Blind SSRF may not call back. Cached or stateful behavior can hide on the first run.
A sanitizer in a wrapper outside the searched file can invalidate a source-only hypothesis.

## Impact Analysis

State who can do what to whom: another user's data, an authenticated action, or a changed
server-side value. Quantify from owned test fixtures, never from production records.

## Lab Case Studies

- Stored marker in an owned profile rendered in another owned account's view: control artifact proves the marker was absent pre-write.
- Object ID changed between two owned accounts: only B's object returned for A's session.
- Fetch parameter pointed at an owned callback: request arrived, proving server-side egress.

## Remediation

Fix at the boundary: centralize object-ownership checks, encode by output context, restrict
outbound destinations, and key cache entries by user or tenant.

## Regression Testing

Replay the same minimal PoC after the fix, confirm all seven validation gates, and check that
the control is present in every route sharing the same handler.

### Decision and remediation review

Example: an invented customer portal stores a public product description and a private order note. A local report shows the public description is rendered to every customer; a separate report shows private notes scoped to their owners. Sharing the first is expected and says nothing about the second. If only a source snippet or missing header is supplied, record the actual control uncertainty, not a confirmed finding. If a private synthetic note appears outside its defined policy in a local fixture, the owner can trace and correct the responsible control, then verify authorized reads still work. Apply regression checks to all paths sharing the affected control.

References for control selection: [OWASP ASVS 5.0.0](https://asvs.owasp.org/downloads/) (requirements, not certification), [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/) and [RFC 9112](https://www.rfc-editor.org/rfc/rfc9112.html) (HTTP/1.1 framing).

## References

MITRE CWE, OWASP WSTG, OWASP ASVS, OWASP Cheat Sheet Series. Record exact versions in
`references/standards/SOURCES.yaml`; do not infer compliance from a standard's name.

Observation-oriented class guidance. A row is a hypothesis source, not a finding.

| Class | Signal from surface | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| IDOR / BOLA | `parameter` carrying an ID; `role` context | Authorization: user A reading/writing user B's object | Compare the same request under two owned test accounts; record both responses | Both accounts see the same permitted scope; object belongs to the tester |
| Function-level auth bypass | `api_route` with admin prefix; `http_method` | Authorization: unprivileged role reaches privileged action | Request the route as a low-privilege test account; observe status and body | Route returns denial consistently; feature is public by design |
| Reflected/stored XSS | `parameter` reflected into HTML or attribute | Integrity: untrusted input becomes executable in another browser | Observe reflection and encoding with inert marker text | Output is escaped; no other user can see the value |
| SSRF / URL fetch | Parameter naming url, host, callback, or import | Integrity/tenant: server fetches attacker-chosen destination | Use an owned callback endpoint; observe whether a request arrives | Callback absence alone does not kill the hypothesis; record insufficient evidence unless destination controls are independently verified |
| SQL / NoSQL injection | Parameter used in search, sort, or filter | Integrity: query structure influenced by input | Observe error shape and boolean/ordering differences with benign values | Independent review establishes the intended query contract and effective controls; identical or blocked responses alone are inconclusive |
| CSRF / GET state change | State-changing route reachable by GET | Authentication: action performs without user intent | Inspect method handling with a test account; no real submission | Requires same-site token or custom header absent from cross-site requests |
| File upload / traversal | Upload form; filename parameter | Integrity: server writes outside intended directory | Observe accepted types and where files are served from | Extension and path normalized; file stored in isolated storage |
| XML external entity processing | XML configuration | Confidentiality or integrity: unintended resource resolution | Review owner-provided parser configuration | External resolution disabled for every applicable parser |
| Unsafe deserialization | Object serialization boundary | Integrity: unrestricted object construction | Review serializer and type policy | Data-only format and explicit schema |
| Server-side template injection | Template rendering boundary | Integrity: template source influenced by untrusted data | Review template/data separation | Template source fixed; inputs treated as data |
| OS command injection | Process invocation | Integrity: unintended interpreter or argument behavior | Review subprocess interface and argument policy | Fixed executable, explicit typed arguments, no shell interpretation |
| HTTP request parsing inconsistency | Proxy and application parsing | Integrity: inconsistent request interpretation | Review protocol configuration and supported versions | Consistent strict framing and local regression evidence |
| Prototype pollution | JavaScript object construction | Integrity: inherited state changes trusted decisions | Review schema and merge policy | Explicit own properties and validated data shape |
| Framework configuration | Deployment settings | Confidentiality or integrity: unintended exposure | Review effective configuration | Intended controls documented and verified |
| Race condition | Redeem, transfer, vote, or coupon endpoint | Money/integrity: one resource consumed twice | Understand sequence from documentation; do not run destructive concurrency | Atomic invariant enforcement verified |
| Business logic | Price, quantity, discount, entitlement fields | Money: client-supplied value trusted by server | Compare displayed total with server-side order total using owned accounts | Server recomputes and rejects the altered value |
| CORS misconfiguration | Reflected origin in `Access-Control-Allow-Origin` | Tenant: credentialed cross-origin read | Observe header reflection with an owned origin | Strict allowlist; credentials not allowed for reflected origins |
| Host-header handling | Forwarded host in generated links or routing | Integrity: poisoning of link or upstream selection | Observe generated absolute URL with owned host value | Host validated against allowlist; no trust in forwarded headers |
| Cache isolation | Cached page keyed without user or tenant dimension | Tenant: one user's response served to another | Compare cache keys with owned accounts | Cache keyed per user/tenant or caching disabled for private data |
| Open redirect / OAuth redirection | `redirect_uri`, `next`, `return` parameter | Authentication: authorization code sent to attacker origin | Observe redirect target using an owned domain | Strict allowlist; code bound to the registered client |
| JWT / session handling | Token in header or cookie | Authentication: token scope or lifetime not enforced | Decode token locally; observe expiry and audience behavior with test accounts | Signature, expiry, and audience all enforced |
| WebSocket | Upgrade endpoint or channel | Authorization: channel subscription crosses users | Compare subscriptions under two owned test accounts | Origin and per-message authorization enforced |

Probe design must follow `zs.rules.active-safety`; candidate labeling follows
`zs.rules.hypothesis-discipline`. No payload here is a proof of exploitability.
