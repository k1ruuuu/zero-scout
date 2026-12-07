---
id: zs.phase.enumeration
name: scanning-and-enumeration-engine
version: 0.1.0
canonical_source: true
phase: P03
description: >
  Canonical enumeration methodology. Maps authorized in-scope assets to testable
  surfaces without testing vulnerabilities or changing target state.
---

# Phase P03 — Scanning & Enumeration Engine

## 1. Objective

Produce a surface map that tells P04 exactly where to look. Enumeration answers
"what exists and how is it reached", never "is it vulnerable".

## 2. Entry conditions

- A P02 inventory exists and follows `zs.schema.asset`.
- `zs.rules.authorization` has been applied, with a written `authorization_ref` per asset.
- `zs.rules.active-safety` is loaded before the first active request.

## 3. Non-negotiable rules

- **Per-asset authorization.** A program-level scope does not cover every host. Record the
  authorization reference in the surface map.
- **No state changes.** Reading responses is allowed; writing records, uploading files,
  sending state-changing requests, or guessing credentials is not.
- **No exploitation.** Enumeration observes. Injection payloads belong to later phases.
- **Budget first.** Define request budget, concurrency, and stop thresholds before starting.
- **Label provenance.** Every surface has a `source` (`passive`, `active-authorized`,
  `documentation`, `source-code`, or `manual`).
- **Link to inventory.** Every surface has an `asset_id` from the P02 inventory.
- **No secrets or personal data** in the surface map.

## 4. Surface classes

| Type | Examples |
|---|---|
| `host` | Reachable hostname or address belonging to an in-scope asset |
| `port` | Observed open service port |
| `service` | Identified service or protocol on a host |
| `path` | Web path or route on an owned host |
| `parameter` | Query, body, header, or cookie parameter accepted by an endpoint |
| `api_route` | Structured API route, including version prefix |
| `http_method` | Accepted method on a route |
| `role` | Observable privilege or identity context |
| `mobile_surface` | Activity, deep link, or endpoint used by a mobile app |
| `iot_surface` | Device interface, local service, or management path |
| `websocket` | Upgrade endpoint or channel |
| `file` | Static file, build artifact, or configuration document |

See `zs.ref.enum.surface-map` for fields and `zs.ref.enum.rate-limits` for budgeting.

## 5. Procedure

The orchestration is `zs.workflow.enumeration` (`workflows/enumeration.yaml`):

```
E01 authorization intake -> E02 host/service discovery -> E03 endpoint and API discovery
    -> E04 parameter and role mapping -> E05 fingerprinting -> E06 surface map handoff
```

Do not begin E02 before E01 passes. Do not promote an observed path to P04 without a
recorded source and asset link.

## 6. Safe probing

Apply `zs.rules.active-safety` throughout:

- Use test accounts you control for any authenticated observation.
- Keep concurrency and request rate inside the documented budget.
- Stop on latency increase, error-rate spike, or unexpected data exposure.
- Re-check scope when a redirect or alias points outside the authorized asset.

## 7. Output contract

- Follows `zs.schema.asset` for inputs and `zs.schema.surface` for outputs.
- Presentation uses `templates/surface-map.md`.
- Required per surface: `id`, `asset_id`, `type`, `value`, `source`, `auth_required`,
  `discovered_at`.
- `generated_at`, `inventory_ref`, and `authorization_ref` are required at the top level.

## 8. Stop conditions

Stop the affected surface or the whole enumeration if:

- Authorization cannot be shown for the asset.
- The target shows signs of degradation.
- A response contains real user data or credentials.
- An asset from P02 was marked `uncertain` or `unrelated`.
- The requested technique is excluded by the rules of engagement.
