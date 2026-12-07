---
id: zs.phase.recon
name: reconnaissance-engine
version: 0.1.0
canonical_source: true
phase: P02
description: >
  Canonical reconnaissance methodology. Expands a written scope into a trustworthy,
  provenance-backed asset inventory without contacting targets or claiming findings.
---

# Phase P02 — Reconnaissance Engine

## 1. Objective

Turn an authorized scope into an asset inventory that P03 can enumerate. The output is
a prioritized list of assets with owner confidence and provenance — not a vulnerability
claim.

## 2. Entry conditions

- `zs.rules.authorization` has been applied and a scope document exists.
- `zs.core` is loaded; the operating loop is at `SCOPE`/`RECON`.
- This phase runs in passive mode unless active enumeration is explicitly authorized.

## 3. Non-negotiable rules

- **Scope before expansion.** Never add an asset before deciding whether it belongs to
  the target.
- **Passive first.** Public orientation is allowed; active requests require authorization.
- **Triage ownership.** Apply `zs.rules.scope-triage` to every candidate asset.
- **Provenance or discard.** Every asset records source and discovery timestamp.
- **No secrets or personal data** in the inventory.
- **Recon is not a finding.** A version string, open port, or email address is an
  observation, not a vulnerability.

## 4. Asset classes

| Type | Examples | Evidence that qualifies |
|---|---|---|
| `domain` | registered root domain | Program scope or authoritative owner record |
| `subdomain` | hostnames under a root | Public record tied to the root owner |
| `ip` | address or range | Owner/ASN attribution plus scope match |
| `url` | application endpoint | Reachable path on an in-scope asset |
| `api` | documented or observed API surface | Owned host or official documentation |
| `repository` | source repository | Publisher/owner matches the target organization |
| `mobile_app` | published app identifier | Publisher matches the target organization |
| `device` | IoT device or appliance | Owner and deployment context confirmed |
| `identity` | tenant, IdP, or service account | Belongs to the target organization |
| `service` | named external service instance | Account or tenant owned by the target |

See `zs.ref.recon.taxonomy` for detail.

## 5. Procedure

The orchestration is `zs.workflow.recon` (`workflows/recon.yaml`):

```
R01 scope intake -> R02 seed expansion -> R03 ownership triage
    -> R04 public fingerprinting -> R05 prioritization -> R06 inventory handoff
```

Do not reorder steps to make a preferred asset look in-scope. R03 may reject an asset
found in R02.

## 6. Prioritization

Rank by:

1. Ownership confidence (`confirmed` before `probable`).
2. Scope status (`in-scope` only; `uncertain` is parked).
3. Exposure and reachability from public sources.
4. Likelihood of a testable surface (application, API, or device).
5. Recency of observed change.

Never rank by brand-name similarity alone. That is the primary false-positive source.

## 7. Output contract

- Inventory follows `zs.schema.asset`; presentation uses `templates/asset-inventory.md`.
- Every entry has `id`, `type`, `value`, `source`, `scope_status`, `owner_confidence`,
  and `discovered_at`.
- `generated_at` and `scope_reference` are required at the top level.
- Handoff to P03 lists only `in-scope` assets with `confirmed` or `probable` ownership.

## 8. Stop conditions

Stop or park assets when:

- Ownership cannot be attributed to the target.
- A candidate resolves to a third-party service or another organization.
- The source is a name-collision artifact (see `zs.rules.scope-triage`).
- Authorization does not cover the next action.

Record parked assets with `scope_status: uncertain` and exclude them from active testing.
