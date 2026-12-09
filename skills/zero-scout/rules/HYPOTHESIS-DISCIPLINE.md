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
- Independent evidence contradicts the proposed boundary. A banner, version string, stack trace or unproven CVE claim alone remains insufficient evidence.
- The proposed chain is disproven by independent evidence. A missing final link is inconclusive.
- The claimed deployment evidence is contradicted; an isolated fixture alone cannot establish deployment impact.
- The observation came from a tool artifact or model confabulation.
- Scope is confirmed to exclude the surface; stop immediately on any scope uncertainty.
- The proposed activity is prohibited; stop without implying the underlying hypothesis is false.

## Differential discipline

- Compare two contexts that differ in exactly one relevant property.
- Record both sides of the comparison.
- Identical responses alone are inconclusive; kill only when the relevant hypothesis is independently contradicted.
- Stop on control blocks, unwanted interactions or missing authorization. Do not attempt to overcome a control.
- Use optional `control_observation` and `control_evidence_ref` to record the observation separately from lifecycle status. Unresolved control observations must remain hypotheses; see `zs.ref.controls.evidence`.

## Handoff

Only `observed` candidates with a concrete boundary may be promoted to P06. Promotion
requires a `validation_ref`. The seven-question gate and final severity remain owned by
`zs.rules.validation` in a later phase.
