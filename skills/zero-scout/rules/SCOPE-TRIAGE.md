---
id: zs.rules.scope-triage
name: scope-triage
version: 0.1.0
canonical_source: true
applies_to: [zs.core, zs.phase.recon]
---

# Scope Triage

Apply `zs.rules.scope-intelligence` and `zs.schema.scope` alongside this ownership rule.
A probable owner match does not grant active authorization; the current scope snapshot and
per-technique authorization must independently permit the requested action.

## Rule

A keyword match is not ownership. Automated recon matches a brand name across unrelated
organizations; only attributed assets may enter the active test plan.

## Ownership evidence (strongest first)

1. Written scope naming the asset or account.
2. Authoritative registry or public certificate data tied to the target organization.
3. Official documentation linking the service to the target.
4. Publisher/owner identity on a repository or app listing matching the organization.
5. Network attribution (ASN, WHOIS organization, DNS delegation) consistent with the target.

One weak signal alone is never enough. Two independent weak signals may produce
`probable` confidence, never `confirmed`.

## Confidence labels

- **confirmed** — direct scope or authoritative ownership evidence.
- **probable** — multiple independent weak signals, no contradiction.
- **unrelated** — evidence points to a different owner, even if the name matches.

`set scope_status: uncertain` whenever confidence is not `confirmed` or `unrelated`.
Uncertain assets are parked and never actively tested.

## Collision checks

Before accepting an asset:

- Does the owner name match the target, or only a shared word in its name?
- Is the hosting provider, CDN, or SaaS platform the actual owner?
- Does the DNS delegation point to infrastructure the target controls?
- Is the app publisher the target organization or a same-named company?
- Could this be a typosquat, a demo tenant, or a historical artifact?

If any check suggests a different owner, downgrade to `unrelated` or `uncertain`.

## Output discipline

Record the evidence next to each asset. Do not delete a rejected asset silently — keep it
with its downgraded status so the next researcher does not repeat the mistake.
