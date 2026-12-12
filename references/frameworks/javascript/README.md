---
id: zs.ref.framework.javascript
name: javascript-context
version: 0.1.0
canonical_source: true
---

# JavaScript Context

Load with `zs.ref.vuln.web`.

- DOM sinks, sanitizer boundaries, prototype pollution and package scripts.
- Client-side security boundaries can be local, browser-origin or cross-user.

## Browser and server boundaries

Browser rendering, server routing and server-side data access are separate trust decisions. React escapes ordinary text by default, but raw HTML rendering needs a well-defined sanitization policy. Next.js server/client separation does not replace access checks on protected operations and data. In Express, order middleware deliberately, validate schemas and enforce permissions in handlers or a common policy layer.

## Secure implementation

Use own-property checks and explicit schema mapping for trusted object construction, avoiding unchecked merges. Keep server-only secrets outside client bundles. Configure trusted proxies, cookies, origins and deployment settings for the actual environment. Pin dependencies and review lockfile changes and package lifecycle scripts.

## Evidence and regression

Record framework/runtime version, release configuration and source commit. Synthetic browser and server tests should verify rendered text handling, authorized route access, tenant isolation and absence of sensitive fields in responses. A client-side defect can violate a local or browser-origin boundary without a server-side consequence.

## Reference

[Express production security practices](https://expressjs.com/en/advanced/best-practice-security/).
