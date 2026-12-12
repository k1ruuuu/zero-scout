---
id: zs.ref.framework.dotnet
name: dotnet-context
version: 0.1.0
canonical_source: true
---

# .NET Context

Load with `zs.ref.vuln.deserialization`.

- BinaryFormatter and typed serializers, identity middleware and Razor output encoding.
- Framework defaults differ by version; record the pinned version.

## Control ownership

ASP.NET Core authentication and authorization middleware have different roles. Define policies and resource-level authorization, not only route identity. Razor normally encodes text; raw output requires trusted content. Browser credential flows need suitable antiforgery controls and cookie policy. Forwarded headers should be trusted only from explicitly configured proxies.

## Secure implementation

Use data-only serialization with explicit types and avoid obsolete unrestricted object serialization. Keep secrets in appropriate managed stores, use parameterized data access and bind allowlisted request models. Configure error handling for production and protect data-protection key material according to deployment topology.

## Evidence and regression

Pin runtime/framework version and effective middleware configuration. Local tests should cover allowed and denied access, resource ownership, antiforgery behavior where applicable, safe rendering and rejection of unsupported data shapes. Do not infer a defect solely from framework version or configuration names.

## Reference

[ASP.NET Core antiforgery guidance](https://learn.microsoft.com/en-us/aspnet/core/security/anti-request-forgery).
