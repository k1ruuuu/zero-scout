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

## Evidence Requirements

Show the request shape, the field or method crossed, the response under two owned roles and
the policy that should have denied it.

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

Centralize authorization in resolvers/interceptors, validate schemas, sign webhooks and
retire shadow versions.

## Regression Testing

Test each transport and version after the fix, including batched queries and subscriptions.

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
