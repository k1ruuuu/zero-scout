---
id: zs.ref.recon.taxonomy
name: asset-taxonomy
version: 0.1.0
canonical_source: true
---

# Asset Taxonomy

Use these classes consistently so inventory validators and downstream phases agree.

| Type | Definition | Minimum evidence |
|---|---|---|
| `domain` | Registered root domain | Scope entry or owner record |
| `subdomain` | Hostname beneath an owned root | Delegation or public record tied to owner |
| `ip` | Address or range | Attribution to the target's network |
| `url` | Concrete path on an owned host | Observed on an in-scope asset |
| `api` | Structured interface | Official docs or owned-host observation |
| `repository` | Source code repository | Owner/publisher match |
| `mobile_app` | Published application package | Publisher match |
| `device` | Physical or virtual appliance | Deployment/owner context |
| `identity` | Tenant, IdP realm, or service identity | Owned by target organization |
| `service` | Third-party service instance | Account or tenant owned by target |

## Fields that must always be present

- `id` — stable, unique within the inventory.
- `value` — the observed asset identifier, not a description.
- `source` — where the observation came from.
- `discovered_at` — timestamp of observation.
- `scope_status` — `in-scope`, `out-of-scope`, or `uncertain`.
- `owner_confidence` — `confirmed`, `probable`, or `unrelated`.

## Common mistakes

- Recording a CDN hostname as the target's own asset.
- Treating a same-named company's repository as in scope.
- Omitting a timestamp, making later attribution impossible.
- Storing a credential or cookie found during observation in the inventory.

Deep source guidance is in `zs.ref.recon.sources`; ownership decisions are governed by
`zs.rules.scope-triage`.
