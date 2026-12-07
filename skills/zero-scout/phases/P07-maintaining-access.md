---
id: zs.phase.maintaining-access
name: post-validation-access-governance
version: 0.2.0
canonical_source: true
phase: P07
optional: true
description: >
  Optional governance layer for separately authorized post-validation access.
  Defines approval, time-boxing, audit, and cleanup obligations; contains no persistence techniques.
---

# Phase P07 — Post-Validation Access Governance

## 1. Objective

Decide whether continued access after validation is separately authorized and strictly
necessary. This phase is optional. Most engagements should stop at P06 and proceed to
P09 or P10.

## 2. Explicit scope

This phase is governance-only. It contains no persistence techniques, payloads, backdoors,
implants, web shells, credential creation, stealth, or startup/configuration modification
instructions. It must never be interpreted as permission to maintain unauthorized access.

## 3. Entry conditions

- A P06 validation passed and produced a finding.
- Separate written authorization explicitly covers the post-validation activity.
- The exact target, objective, permitted technique category, and time window are recorded.
- A named cleanup owner and revocation path exist before any action.

## 4. Non-negotiable rules

- No separate grant, no continued access.
- Existing P06 evidence should be preferred over additional access.
- Access must be attributable to the test and revocable by the owner.
- No real user data, third-party systems, credential reuse, persistence, or concealment.
- Record objective, approver reference, start/end times, and every action.
- P08 owns cleanup when tester-created artifacts or access exist.

## 5. Decision gate

Proceed only if written authorization explicitly names the target and activity, the
objective cannot be met from P06 evidence, the time window is bounded, and cleanup can
be verified. Otherwise record not_performed or not_applicable and continue to P09
or P10.

## 6. Procedure

See workflows/maintaining-access.yaml for the orchestration:

M01 authorization re-check -> M02 necessity gate -> M03 minimal authorized observation
-> M04 time-boxed audit -> M05 cleanup handoff to P08

No technique detail belongs in this phase.

## 7. Output contract

Follow zs.schema.access-session and templates/access-session.md. Status cleaned
requires a cleanup_ref from P08. A skipped phase must not fabricate a session record.

## 8. Stop conditions

Stop immediately when authorization expires, scope becomes ambiguous, real user data
or a third-party system is encountered, the owner requests revocation, or cleanup cannot
be guaranteed.
