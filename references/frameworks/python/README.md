---
id: zs.ref.framework.python
name: python-context
version: 0.1.0
canonical_source: true
---

# Python Context

Load with `references/audit/PATTERNS.md`.

- Serializers, template autoescaping, subprocess and path handling.
- Framework middleware order and debug configuration.
- Source leads must name a pinned commit and a call path.

## Control ownership

For Django, review authentication middleware, view-level permission checks and queryset ownership constraints. CSRF protection is relevant to browser credential flows; keep template autoescaping and avoid marking untrusted content as safe. Production settings must define intended hosts, debug policy, HTTPS and cookie behavior. FastAPI dependencies can centralize identity and authorization but data validation alone does not establish permission. Flask extensions and application setup determine controls; do not assume framework parity.

## Secure implementation

Use parameterized queries and explicit schema models; avoid untrusted native object deserialization, direct shell interpretation and unconstrained file paths. Keep template sources application-owned. Configure outbound clients and timeouts according to the service's trust policy. Protect secret and runtime settings separately from source.

## Evidence and regression

Pin the Python/framework versions and deployment settings. Review tests for authorized and denied routes, tenant isolation, input validation, response encoding and configuration invariants. Run only on synthetic fixtures and preserve test outputs without credentials.

## Reference

[Django deployment checklist](https://docs.djangoproject.com/en/5.1/howto/deployment/checklist/) (version-specific example; use the installed version's guide).
