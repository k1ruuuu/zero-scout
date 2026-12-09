---
id: zs.ref.framework.php
name: php-context
version: 0.1.0
canonical_source: true
---

# PHP Context

Load with `references/audit/PATTERNS.md`.

- Object injection, stream wrappers, type juggling and include paths.
- Configuration-driven behavior must be tied to a pinned deployment.

## Control ownership

In Laravel, distinguish authentication guards from gates/policies and resource-level permission checks. Validation rules and model mass-assignment configuration are not substitutes for authorization. For browser sessions, use the framework's CSRF protection, suitable cookie settings and session lifecycle controls. Blade's normal escaped output and explicitly raw output have different trust requirements.

## Secure implementation

Use prepared queries or framework query bindings, map allowed request fields to domain objects and avoid deserializing untrusted native PHP objects. Keep include paths and executable selection application-owned. Disable production debug output, protect environment configuration and restrict deployment document roots. Use strict input types and compare values according to intended semantics.

## Evidence and regression

Pin PHP/framework versions and effective deployment configuration. Verify allowed and denied policy outcomes, field allowlists, tenant-scoped queries and expected session behavior using synthetic records. Review environment and document-root controls without collecting secrets.

## References

- [Laravel authorization](https://laravel.com/php/docs/authorization)
- [Laravel CSRF protection](https://laravel.com/php/docs/csrf)
