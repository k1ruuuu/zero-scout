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

### Advanced mechanism and trust model

Separate transport, application identity, operation dispatch, resource authorization and response projection. REST, GraphQL, gRPC and WebSocket may share a backend while exposing different lifecycle and permission boundaries. API documentation describes the expected contract, not proof of effective enforcement. Establish version inventory, service ownership, callers, data classifications and intended operational budgets.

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

### Advanced control assurance

| Control area | Design invariant and rationale | Defensive verification evidence |
|---|---|---|
| Object/property/function authorization | Operation visibility and schema definitions are not permission grants. Apply policy at the owning service and project only authorized response fields. | Review contract and policy test matrices for owned synthetic records and expected field visibility. |
| Authentication and connection lifetime | Identity at connection establishment does not authorize all later operations. Define expiry, renewal and revocation for long-lived channels. | Review local message-processing tests and fixed-clock lifecycle assertions; no external messages. |
| Resource budgets | Limit accepted input sizes and service work based on the API contract. Rate policy and per-operation cost are separate. | Review configuration and bounded local unit tests of cost accounting; do not infer service-wide availability failure. |
| Sensitive business flows | The API must preserve owner-defined transaction and entitlement invariants across valid operations. | Review synthetic final-state tests and business owner policy rather than assuming all unusual usage is invalid. |
| Inventory and retirement | Document versions, owners and compatibility guarantees; retiring or legacy versions need maintained policy. | Compare approved inventory to owner-provided deployed artifacts and contract tests. |
| External API consumption and webhooks | Treat third-party responses and event delivery as untrusted data. Validate schema and authentication according to the provider contract, and define replay/duplicate handling. | Use mocked providers, synthetic events and local contract tests; never reuse production secrets. |
| Transport-specific differences | GraphQL resolver checks, gRPC service policies and WebSocket message permissions require explicit control ownership; REST method semantics do not transfer automatically. | Review each transport's contract and local test coverage independently. |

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

### Worked assurance case

A mock API schema contains an internal field but the local response projection never emits it to an unauthorized role. Schema visibility is not proof of data exposure. An archived API version with unknown deployment state is an inventory gap, not a confirmed authorization defect. The owner can resolve the uncertainty with deployment inventory and synthetic regression records.

**Decision rule:** distinguish a documented control defect, expected behavior, insufficient evidence and a confirmed defect in a synthetic fixture. Never infer production impact from the fixture alone.

## Remediation

Centralize authorization in resolvers/interceptors, validate schemas, sign webhooks and
retire shadow versions.

## Regression Testing

Test each transport and version after the fix, including batched queries and subscriptions.

### Acceptance and regression contract

Preserve positive and negative local controls; record version, policy identifier, fixture provenance, expected result, actual result and remaining coverage gaps. A passing test covers only its stated invariant. P04 remains read-only; changes to real deployments require separate owner authorization and rollback.

## References

[OWASP API Security Top 10 2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/) (API1 through API10 are awareness categories, not a compliance checklist); [ASVS 5.0.0](https://asvs.owasp.org/downloads/).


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
