---
id: zs.rules.hypothesis-discipline
name: hypothesis-discipline
version: 0.1.0
canonical_source: true
applies_to: [zs.core, zs.phase.vuln-research]
---

# Hypothesis Discipline

## Rule

A candidate is a hypothesis until observation proves a boundary. It is never a finding in
P04, and a model-generated explanation is never evidence.

## Labels

- **hypothesis** — class and boundary are proposed, not yet observed.
- **observed** — a differential observation supports the boundary; not yet validated.
- **killed** — the candidate failed a kill criterion; reason is recorded.
- **promoted** — handed to P06 with a `validation_ref`; still not a final finding.

## Required for every candidate

- A `surface_id` linking to the P03 surface map.
- A `class` from a registered playbook.
- A one-sentence `hypothesis` with the boundary it would cross.
- An `observed_evidence` entry describing what actually changed, or an explicit note that
  observation is pending.
- A `confidence` label and a `next_action`.

## Kill criteria

Kill the candidate if:

- The behavior is intended functionality and no boundary is crossed.
- The output is only a banner, version string, stack trace, or unproven CVE claim.
- The result depends on a chain whose final link is unproven.
- Reproduction requires a modified local environment rather than the live target.
- The observation came from a tool artifact or model confabulation.
- The surface is out of scope or ownership is uncertain.
- The probe would require state change, credential guessing, or real user data.

## Differential discipline

- Compare two contexts that differ in exactly one relevant property.
- Record both sides of the comparison.
- If both sides behave the same, kill the hypothesis rather than reinterpreting it.

## Handoff

Only `observed` candidates with a concrete boundary may be promoted to P06. Promotion
requires a `validation_ref`. The seven-question gate and final severity remain owned by
`zs.rules.validation` in a later phase.
