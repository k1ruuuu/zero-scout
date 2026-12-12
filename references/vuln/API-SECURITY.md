---
id: zs.ref.vuln.api
name: api-security-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# API Security Playbook

## Overview

APIs expose structured interfaces where object identity, schema fields and transport modes
create distinct boundaries. REST, GraphQL, gRPC and WebSocket require different checks.

## Security Model

Every endpoint, field, subscription and mutation is a principal-to-asset boundary. Schema
validation, field-level authorization and rate policy are separate controls.

## Technical Background

GraphQL resolvers, REST handlers, gRPC interceptors and WebSocket upgrade/subscribe all
resolve authorization differently. Batching and cost accounting change resource consumption.

### API control model

Treat the contract (OpenAPI, GraphQL schema or protobuf definition) as a description, not an authorization boundary. REST resources, GraphQL resolvers, gRPC methods and WebSocket messages have different dispatch and lifecycle models. Enforce authentication and object/function/field authorization at the appropriate application boundary for each; a successful connection does not authorize every subsequent message.

Define explicit request and response schemas, maximum sizes and documented cost limits. For GraphQL, distinguish depth/complexity from authorization; use bounded local contract tests rather than load tests. For webhooks, validate origin authenticity, message integrity, freshness and replay handling according to the provider contract. Maintain an owner-approved inventory of versions and deprecation dates. Third-party response data should be validated like other untrusted input.

Regression checks cover role-based expected outcomes, schema conformance, intentional public fields, backward compatibility and removal or equal protection of retired versions. Use mock services and fixed fixtures for resource-budget assertions; never infer unbounded availability impact from a single expensive operation.

### Contract and transport independence

An API contract defines shape and semantics; it cannot by itself establish identity or permission. REST exposes operations through HTTP semantics, GraphQL through fields/resolvers, gRPC through service methods, and WebSocket through a connection plus subsequent messages. The owner should identify the enforcement points for each transport and how authorization context is established, refreshed and revoked. Gateway policy is useful for broad access and quotas, but service-level resource and field policy remains essential.

Schema conformance includes type, presence, range and size constraints; semantic constraints depend on the business domain. Treat upstream service and webhook data as untrusted unless an explicit authenticated trust relationship and validation contract say otherwise. Webhook integrity, freshness and deduplication serve different purposes. Version inventories should include deployment ownership, intended consumers, support state and equivalent controls for still-supported versions.

Resource control uses owner-defined cost and size budgets. Per-identity quotas, overall service capacity, pagination bounds and application timeouts address different failure modes. A valid expensive operation does not itself demonstrate an availability failure. Use local budget models and supplied metrics rather than stress testing external endpoints.

## Classification

CL-API in `zs.ref.taxonomy.registry`; CWE hints are supporting metadata and may overlap with
authorization classes.

## Root Cause

Resolver-level authorization gaps, permissive schema validation, missing webhook origin
checks, unversioned inventory and implicit trust between dependent services.

## Preconditions

Owned roles, API schema or specification, inventory of versions, and authorization for any
read-only probe.

**Phase boundary:** P04 is read-only and limited to authorized source/configuration review or already supplied redacted observations. State-changing checks, if required, are P06 only, with explicit written authorization, isolation, owner review and cleanup obligations. No live exploitation, credential reuse, real user data or destructive activity is authorized by this playbook.

## Security Controls

Field-level authorization, strict schema validation, allowlisted origins, webhook signatures,
per-method rate limits and an API inventory with lifecycle ownership.

### API control coverage

| Risk family (OWASP 2023) | Design control | Regression artifact |
|---|---|---|
| API1/API3/API5 authorization | Object, field and function policy | Local permission decision matrix |
| API2 authentication | Verified identity and credential lifecycle | Synthetic authentication state tests |
| API4 resource consumption | Explicit cost, size and timeout budgets | Local bounded-input contract tests |
| API6 sensitive business flows | Owner-defined invariant and allowed workflow | Synthetic transition tests |
| API7 outbound request policy | Constrained destinations and service identity | Mock outbound policy tests |
| API8 configuration | Reviewed effective deployment policy | Configuration snapshot assertions |
| API9 inventory | Approved version inventory and retirement process | Contract coverage per supported version |
| API10 upstream trust | Response validation and authenticated integrations | Mock upstream success and rejection cases |

API risk categories are broad descriptions, not one-to-one CWE mappings. A case may involve several controls; identify the primary root cause and cite evidence for each distinct impact.

## Evidence Requirements

Show the request shape, the field or method crossed, the response under two owned roles and
the policy that should have denied it.

### Control-assurance interpretation

Gateway schema enforcement does not establish resolver-level authorization or business invariants. A supplied schema proves intended interface shape, while an owner regression report can establish a bounded policy decision. Treat unsupported transports and versions as coverage gaps. See zs.ref.controls.interpretation and `zs.ref.controls.evidence`. These references do not authorize overcoming protections. In legacy lookup tables, a kill criterion is only valid with independent evidence of the assessed hypothesis; a blocked or identical response alone is inconclusive.

## False Positive

An unlisted route that is intentionally public; a validation error that is safely handled;
a deprecated API behind the same authorization middleware.

## False Negative

Batched queries can hide per-field authz gaps; WebSocket messages may be authorized only at
handshake; gRPC metadata may be ignored by a gateway.

## Impact Analysis

Name the exposed data, mutation or resource cost and the roles affected.

## Lab Case Studies

- Sensitive GraphQL field readable by low-privilege owned role: field authz gap.
- WebSocket channel subscribed across two owned tenants: per-message authz gap.
- Webhook accepted from an owned untrusted origin: missing signature check.

## Remediation

Centralize authorization in resolvers/interceptors, validate schemas, authenticate webhook messages according to the integration contract and
retire shadow versions.

## Regression Testing

Test each transport and version after the fix, including batched queries and subscriptions.

### Evidence interpretation

An invented API exposes a public product field and a restricted internal cost field. The schema lists both. That schema is inventory evidence, not proof of unauthorized disclosure. A local test report with documented role policy and actual synthetic field visibility can establish whether the control holds. The owner should test authorized clients as well as denied field access and preserve compatibility for legitimate consumers. No external requests are needed.

Reference: [OWASP API Security Top 10 2023](https://owasp.org/projects/api-security-project/) and [ASVS 5.0.0](https://asvs.owasp.org/downloads/).

## References

OWASP API Security Top 10, OWASP WSTG, MITRE CWE.

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| GraphQL field-level authz | Sensitive field in schema | Authorization: unprivileged role reads privileged field | Query field with owned low-privilege account | Field resolver enforces authz |
| Batching cost bypass | Repeated aliases or mutations | Availability: unbounded work from one request | Review published cost limits; do not run DoS | Cost accounting enforced |
| REST verb tampering | GET performs state change | Integrity/CSRF: action via unexpected verb | Inspect method handling with owned account | Method guard enforced |
| Shadow or deprecated version | v1/beta/legacy routes | Authorization: older route lacks current checks | Read-only request to owned test account | Route disabled or equally guarded |

Never batch thousands of requests. P04 records hypotheses; P06 proves impact under an
explicit PoC tier.
