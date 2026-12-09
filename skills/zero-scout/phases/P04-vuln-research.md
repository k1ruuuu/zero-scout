---
id: zs.phase.vuln-research
name: vulnerability-research
version: 0.1.0
canonical_source: true
phase: P04
description: >
  Canonical vulnerability research methodology. Converts observed surfaces into
  classified hypotheses and evidence-backed candidates without claiming findings.
---

# Phase P04 — Vulnerability Research

## 1. Objective

Find candidate security boundaries using the P03 surface map. The output is a candidate
list with an explicit hypothesis and observed evidence — not a reportable finding.

## 2. Entry conditions

- A P03 surface map follows `zs.schema.surface`.
- `zs.rules.active-safety` and `zs.rules.hypothesis-discipline` are loaded.
- Written authorization still covers every surface being probed.

## 3. Non-negotiable rules

- **Hypothesis first.** Every candidate begins as a labeled hypothesis.
- **Class from signal.** Choose a class because a surface or observation supports it, not
  because it is popular. Use `zs.ref.vuln.index`.
- **One variable at a time.** Change one input between observations so the cause is known.
- **Differential observation.** Compare two authorized contexts (user A vs user B,
  authenticated vs anonymous) before claiming a boundary.
- **P04 is read-only.** Source review and differential observation must not create, mutate,
  upload, execute, or persist anything on the target. State-changing proof belongs to P06
  tier 2 (`controlled-state`) or tier 3 (`high-impact`) with explicit authorization and an
  `isolation_ref` per `zs.rules.poc-discipline`. Do not guess credentials or reuse secrets.
- **Confabulation is not evidence.** A plausible model explanation stays a hypothesis.
- **Do not overclaim.** Apply `zs.rules.hypothesis-discipline`; identical or blocked observations alone do not disprove a hypothesis. Stop on a control block or missing authorization. Load `zs.ref.controls.index` and the relevant control-assurance reference to interpret owner-supplied records; do not seek a way around the protection.

## 4. Domain playbooks

| Domain | ID | Load when |
|---|---|---|
| Web application | `zs.ref.vuln.web` | Surfaces are paths, parameters, APIs, roles |
| Network / Internet | `zs.ref.vuln.network` | Surfaces are hosts, ports, services, protocols |
| Mobile (Android/iOS) | `zs.ref.vuln.mobile` | Surfaces are app packages, deep links, local storage |
| IoT | `zs.ref.vuln.iot` | Surfaces are device interfaces, local services, firmware |

Routing from surface type to class is in `zs.ref.vuln.index`. A candidate may span
domains; record the primary domain in `zs.schema.candidate`.

## 5. Procedure

The orchestration is `zs.workflow.vuln-research` (`workflows/vuln-research.yaml`):

```
V01 surface intake -> V02 class hypothesis -> V03 probe design
    -> V04 differential observation -> V05 candidate classification -> V06 handoff to P06
```

P05 source auditing may supply leads at V02, but source evidence alone never promotes a
candidate. A code location is a lead, not proof of production behavior.

## 6. Probe design

- Prefer read-only requests and public metadata.
- Use dedicated test accounts for both sides of a cross-user comparison.
- Stay inside the P03 request budget and stop thresholds.
- Record the exact input changed and the response difference.
- Do not include real user data, tokens, or cookies in candidate notes.

## 7. Output contract

- Follows `zs.schema.asset` and `zs.schema.surface` as inputs.
- Produces `zs.schema.candidate`; presentation uses `templates/candidate.md`.
- Required per candidate: `id`, `surface_id`, `class`, `hypothesis`, `boundary`, `status`,
  `confidence`, `observed_evidence`, `next_action`.
- `generated_at`, `surface_ref`, and `authorization_ref` are required at the top level.

## 8. Stop conditions

Stop or kill the candidate if:

- Authorization is unclear for the surface.
- A probe changes target state or exposes real user data.
- The observed behavior is intended functionality with no boundary crossed.
- The impact depends only on an unproven chain.
- The response is a tool artifact or a modified local environment.

Candidates that survive observation are handed to P06 for the validation gate.
