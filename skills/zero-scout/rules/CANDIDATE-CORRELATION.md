---
id: zs.rules.candidate-correlation
name: candidate-correlation
version: 0.1.0
canonical_source: true
applies_to: [zs.core, zs.phase.vuln-research, zs.phase.source-audit, zs.phase.exploit-validation]
---

# Candidate Correlation

## Rule

Behavioral candidates from P04 and source leads from P05 are correlated **after both are
available**. Source leads never flow back into P04 and never bypass P06.

## Inputs

- P04 candidate inventory (`zs.schema.candidate`).
- P05 source lead inventory (`zs.schema.source-lead`).
- Authorization references from both inventories; a mismatch blocks correlation.

## Match keys

Compare, in order:

1. Root cause or responsible component.
2. Endpoint, route, or exported component.
3. Security boundary crossed.
4. Evidence IDs and pinned source commit.

A match on a single weak signal is not enough to merge records.

## Dispositions

- **merged** — one root cause; create a merged candidate referencing both source IDs.
- **independent** — distinct root causes; both proceed to P06.
- **conflicting** — records disagree; stop and resolve before validation.
- **insufficient** — evidence is missing or redacted beyond use; park the record.

## Handoff

Only `merged` and `independent` records may enter P06 with a `correlation_ref`.
Correlation is not validation: P06 still owns PoC reproduction, the seven-question gate,
and severity. Never mark a record promoted here.

## Stop conditions

Stop if ownership/authorization differs, if a source lead is from an unpinned commit, or
if merging would hide a distinct boundary crossing.
