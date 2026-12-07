---
id: zs.ref.recon.sources
name: passive-sources
version: 0.1.0
canonical_source: true
---

# Passive Sources and Their Limits

Passive sources support orientation and ownership triage. They do not prove a
vulnerability and do not authorize active testing.

## Source categories

| Category | Useful for | Cannot prove |
|---|---|---|
| Program scope page | Authorized assets and exclusions | Hidden or unlisted assets |
| Public certificates | Hostnames historically associated with a domain | Current ownership or reachability |
| DNS records | Delegation and infrastructure attribution | Application logic |
| Public code repositories | Internal naming, service topology, documentation links | Production exposure |
| App listings | Publisher identity, package identifiers | Backend ownership |
| Archived web pages | Historical endpoints and deprecated paths | Current behavior |
| Vendor documentation | Service tenancy and product names | Authorization to test |

## Handling rules

- Record the category, not just a raw value; `source` must be reproducible by a reviewer.
- Treat historical data as historical. Do not promote it to an active target without
  current ownership evidence.
- Do not collect credentials, cookies, or personal data while browsing public sources.
- Re-run `zs.rules.scope-triage` when a new source contradicts an earlier attribution.
- If a source returns data belonging to a third party, mark the asset `unrelated` and
  stop inspecting it.

## Escalation to active work

Active requests require all of:

- written authorization covering the asset,
- `scope_status: in-scope`,
- `owner_confidence: confirmed` or `probable`,
- the P03 workflow gate to be reached.
