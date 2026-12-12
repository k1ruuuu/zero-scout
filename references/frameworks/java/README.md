---
id: zs.ref.framework.java
name: java-context
version: 0.1.0
canonical_source: true
---

# Java Context

Load with `zs.ref.vuln.deserialization`.

- Native serialization filters, reflection and framework bindings.
- Dependency versions must be verified against an advisory before applicability.

## Control ownership

Spring Security filter chains establish authentication and request authorization; service and object-level authorization remain necessary for protected operations. Define method authorization policy and check where proxy-mediated method security applies. Browser sessions require appropriate CSRF protection; stateless credential flows have different requirements.

## Secure implementation

Prefer data-only serialization and explicit DTOs. Restrict object construction and validate schemas; do not accept arbitrary native serialized objects. Configure XML parser features separately. Use query parameter binding, context-appropriate output encoding, narrow dependency permissions and production-safe diagnostics.

## Evidence and regression

Record JDK, framework and dependency versions, effective security configuration and pinned commit. Use synthetic service/controller tests for permitted and denied roles, object isolation, schema validation and expected CSRF enforcement. Review runtime configuration rather than inferring behavior from annotations alone.

## Reference

[Spring Security CSRF documentation](https://docs.spring.io/spring-security/reference/servlet/exploits/csrf.html).
