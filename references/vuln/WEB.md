---
id: zs.ref.vuln.web
name: web-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# Web Application Playbook

Observation-oriented class guidance. A row is a hypothesis source, not a finding.

| Class | Signal from surface | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| IDOR / BOLA | `parameter` carrying an ID; `role` context | Authorization: user A reading/writing user B's object | Compare the same request under two owned test accounts; record both responses | Both accounts see the same permitted scope; object belongs to the tester |
| Function-level auth bypass | `api_route` with admin prefix; `http_method` | Authorization: unprivileged role reaches privileged action | Request the route as a low-privilege test account; observe status and body | Route returns denial consistently; feature is public by design |
| Reflected/stored XSS | `parameter` reflected into HTML or attribute | Integrity: untrusted input becomes executable in another browser | Observe reflection and encoding with inert marker text | Output is escaped; no other user can see the value |
| SSRF / URL fetch | Parameter naming url, host, callback, or import | Integrity/tenant: server fetches attacker-chosen destination | Use an owned callback endpoint; observe whether a request arrives | Callback absence alone does not kill the hypothesis; check blind SSRF and a server-fixed destination |
| SQL / NoSQL injection | Parameter used in search, sort, or filter | Integrity: query structure influenced by input | Observe error shape and boolean/ordering differences with benign values | Identical results; errors are generic; no structural change |
| CSRF / GET state change | State-changing route reachable by GET | Authentication: action performs without user intent | Inspect method handling with a test account; no real submission | Requires same-site token or custom header absent from cross-site requests |
| File upload / traversal | Upload form; filename parameter | Integrity: server writes outside intended directory | Observe accepted types and where files are served from | Extension and path normalized; file stored in isolated storage |
| XXE / deserialization / SSTI | XML upload; template preview; serialized cookie | Integrity: parser or renderer executes supplied structure | Use inert marker values; observe parse/reflection behavior | Entity/external resolution disabled; template treats input as data |
| Race condition | Redeem, transfer, vote, or coupon endpoint | Money/integrity: one resource consumed twice | Understand sequence from documentation; do not run destructive concurrency | Idempotency key or single-use token enforced |
| Business logic | Price, quantity, discount, entitlement fields | Money: client-supplied value trusted by server | Compare displayed total with server-side order total using owned accounts | Server recomputes and rejects the altered value |
| CORS misconfiguration | Reflected origin in `Access-Control-Allow-Origin` | Tenant: credentialed cross-origin read | Observe header reflection with an owned origin | Strict allowlist; credentials not allowed for reflected origins |
| Host-header handling | Forwarded host in generated links or routing | Integrity: poisoning of link or upstream selection | Observe generated absolute URL with owned host value | Host validated against allowlist; no trust in forwarded headers |
| Cache isolation | Cached page keyed without user or tenant dimension | Tenant: one user's response served to another | Compare cache keys with owned accounts | Cache keyed per user/tenant or caching disabled for private data |
| Open redirect / OAuth redirection | `redirect_uri`, `next`, `return` parameter | Authentication: authorization code sent to attacker origin | Observe redirect target using an owned domain | Strict allowlist; code bound to the registered client |
| JWT / session handling | Token in header or cookie | Authentication: token scope or lifetime not enforced | Decode token locally; observe expiry and audience behavior with test accounts | Signature, expiry, and audience all enforced |
| WebSocket | Upgrade endpoint or channel | Authorization: channel subscription crosses users | Compare subscriptions under two owned test accounts | Origin and per-message authorization enforced |

Probe design must follow `zs.rules.active-safety`; candidate labeling follows
`zs.rules.hypothesis-discipline`. No payload here is a proof of exploitability.
