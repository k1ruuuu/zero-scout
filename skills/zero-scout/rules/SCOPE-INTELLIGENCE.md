---
id: zs.rules.scope-intelligence
name: scope-intelligence
version: 0.1.0
canonical_source: true
applies_to: [zs.core, zs.phase.recon, zs.phase.enumeration]
---

# Scope Intelligence

## Rule

Scope is an explicit, versioned authorization snapshot, not a keyword match or an
assumption based on DNS, hosting, branding, or redirects. Every active target must be
evaluated against the current snapshot and carry its own authorization reference.

## Matching and precedence

- Exact asset matches are preferred over wildcard matches.
- A wildcard such as *.example.com matches subdomains, not example.com itself.
- An explicit exclusion overrides every matching inclusion, even if the inclusion is
  more specific.
- Child assets inherit exclusions from parent assets.
- A target with no matching inclusion is uncertain and must not be actively tested.
- An expired snapshot or expired entry is uncertain and blocks active testing.
- An included asset without an authorization reference is uncertain.
- Missing technique allowlists permit passive research only. Active techniques require
  an explicit allowlist entry and must still satisfy the separate authorization gate.

## Ownership and infrastructure

- A DNS CNAME, shared IP, CDN, cloud provider, SaaS hostname, or certificate match does
  not prove the underlying service is owned by the program.
- If a target resolves or aliases to a third-party service, require explicit scope language
  naming that service or park the asset as uncertain.
- A redirect is a new target. Re-evaluate every redirect destination before following it.
- Never inherit authorization from a parent domain to a third-party destination.

## Snapshot lifecycle

Record the source URL or program reference, retrieval timestamp, expiry, and a stable
scope identifier. Refresh the snapshot when program rules change or before its expiry.
Do not silently extend an expired snapshot. Preserve previous snapshots for audit history.

## Decision output

For every asset decision, record:
- scope_status: in-scope, out-of-scope, or uncertain
- matched_entry_id and authorization_ref when available
- requested technique and whether that technique is explicitly allowed
- reason for the decision and snapshot expiry

A scope match is not a substitute for the authorization gate. Scope eligibility and
technique authorization are separate decisions.
