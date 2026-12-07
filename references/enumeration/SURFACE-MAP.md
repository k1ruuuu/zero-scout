---
id: zs.ref.enum.surface-map
name: surface-map-taxonomy
version: 0.1.0
canonical_source: true
---

# Surface Map Taxonomy

A surface is a specific, addressable place to test. It is not a vulnerability and not a
general observation about a host.

## Required fields

| Field | Meaning |
|---|---|
| `id` | Stable unique identifier within the map |
| `asset_id` | Identifier of the P02 inventory asset this surface belongs to |
| `type` | One of the declared surface classes |
| `value` | The concrete host, path, parameter, route, or service identifier |
| `source` | How it was observed |
| `auth_required` | Boolean: is an authenticated test context needed |
| `discovered_at` | Timestamp of observation |

Optional fields: `method`, `notes`, `tags`, `parent_id`.

## Source labels

- `passive` — observed without contacting the target.
- `active-authorized` — observed through an authorized active request.
- `documentation` — published by the owner.
- `source-code` — observed in an authorized code review.
- `manual` — added by the tester with a documented reason in `notes`.

## Common mistakes

- Recording a whole domain as a surface instead of its concrete paths.
- Omitting `asset_id`, so P04 cannot tie the surface back to scope.
- Marking a surface `active-authorized` without an `authorization_ref` at the top level.
- Storing a cookie, token, or personal record as the surface `value`.
- Treating a fingerprint or banner as a finding.

Ownership decisions remain governed by `zs.rules.scope-triage`; safe probing by
`zs.rules.active-safety`.
