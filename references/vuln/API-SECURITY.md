---
id: zs.ref.vuln.api
name: api-security-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# API Security Playbook

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| GraphQL field-level authz | Sensitive field in schema | Authorization: unprivileged role reads privileged field | Query field with owned low-privilege account | Field resolver enforces authz |
| Batching cost bypass | Repeated aliases or mutations | Availability: unbounded work from one request | Review published cost limits; do not run DoS | Cost accounting enforced |
| REST verb tampering | GET performs state change | Integrity/CSRF: action via unexpected verb | Inspect method handling with owned account | Method guard enforced |
| Shadow or deprecated version | v1/beta/legacy routes | Authorization: older route lacks current checks | Read-only request to owned test account | Route disabled or equally guarded |

Never batch thousands of requests. P04 records hypotheses; P06 proves impact under an
explicit PoC tier.
