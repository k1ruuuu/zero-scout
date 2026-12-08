---
id: zs.rules.finding-dedup
name: finding-deduplication
version: 0.1.0
canonical_source: true
applies_to: [zs.core, zs.phase.bug-bounty, zs.phase.reporting]
---

# Finding Deduplication

## Rule

One root cause produces one report. Fingerprints identify candidates for human review;
they never merge or dismiss findings automatically.

## Root fingerprint

Compute SHA-256 over a JSON array of, in order:

1. `component` — affected code or service component.
2. `endpoint` — route, function, or component surface.
3. `root_cause` — the underlying defect, not the symptom.
4. `class` — finding class from `zs.schema.finding`.

Use compact JSON separators and no sorting. Two records with the same digest are
`possible_duplicates`, not confirmed duplicates.

## Evidence fingerprint

Compute a separate SHA-256 over the sorted set of evidence digests. It distinguishes
findings that share a root cause but were proven with different artifacts.

## Decision

- Identical root fingerprint **and** identical evidence fingerprint: likely duplicate;
  keep the stronger evidence and cross-reference.
- Identical root fingerprint with different evidence: compare impact before merging.
- Different root fingerprint but same endpoint: related, not duplicate.
- Chained findings: cross-reference every link, never collapse a distinct boundary.

## Prohibited

- Auto-closing a finding from a fingerprint match.
- Splitting one root cause into multiple submissions.
- Using a fingerprint to hide a materially different impact.

Record the decision and its reason in the dedup inventory for review.
