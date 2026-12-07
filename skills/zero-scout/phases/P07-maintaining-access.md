---
id: zs.phase.maintaining-access
name: maintaining-access
version: 0.1.0
canonical_source: true
phase: P07
optional: true
description: >
  Optional governance layer for authorized post-validation access. Defines decision gates,
  time-boxing, and audit obligations; contains no persistence techniques.
---

# Phase P07 — Maintaining Access (Governance)

## 1. Objective

Decide whether continued access after validation is authorized and necessary, and ensure
it is bounded, auditable, and cleaned up. This phase is optional. Most engagements should
stop at P06 and proceed to reporting.

## 2. Explicit scope of this document

This phase contains **no persistence techniques, payloads, backdoors, implants,
web shells, credential creation, or startup/configuration modification instructions**. It
governs decisions and records only. A contribution adding technique content violates the
phase contract.

## 3. Entry conditions

- A P06 validation passed and produced a finding.
- Written authorization explicitly covers post-validation access as a separate grant.
- `zs.rules.post-exploitation-scope` and `zs.rules.authorization` are loaded.
- A named cleanup owner and an expiry time are recorded before any action.

## 4. Non-negotiable rules

- **No separate grant, no continued access.** Program scope is not enough.
- **Minimum necessary.** Only the access needed for the stated objective, for the shortest
  agreed window.
- **Identifiable and revocable.** Access must be attributable to the test and revocable by
  the owner.
- **No real user data, no third-party systems, no credential reuse.**
- **No concealment.** Do not disable logging, alter evidence, or hide activity.
- **Audit everything.** Record objective, times, approver reference, and actions.
- **Cleanup is mandatory.** P08 owns cleanup; P07 records `cleanup_owner` and hands off.

## 5. Decision gate

Proceed only if all of the following are true:

- The authorization names post-validation access explicitly.
- The objective cannot be met from P06 evidence alone.
- The target and time window are named.
- The cleanup owner and revocation path are named.
- The rules of engagement do not prohibit the activity.

If any item is missing, record the session as `planned` with a note that it was not
performed, and continue to P09.

## 6. Procedure

The orchestration is `zs.workflow.maintaining-access` (`workflows/maintaining-access.yaml`):

```
M01 authorization re-check -> M02 necessity gate -> M03 minimal controlled access
    -> M04 time-boxed observation -> M05 cleanup handoff to P08
```

Do not improvise beyond M03. No technique detail belongs here or in any canonical rule.

## 7. Output contract

- Follows `zs.schema.access-session` and `templates/access-session.md`.
- Required per session: `id`, `target_ref`, `objective`, `started_at`, `expires_at`,
  `status`, `cleanup_owner`.
- `generated_at` and `authorization_ref` are required at the top level.
- Status `cleaned` requires a `cleanup_ref` from P08.

## 8. Stop conditions

Stop and hand off immediately if:

- The session reaches `expires_at`.
- Scope becomes ambiguous or expands.
- Real user data or a third-party system is encountered.
- The owner requests termination or revocation.
- Cleanup cannot be guaranteed.
