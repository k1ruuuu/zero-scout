---
id: zs.phase.reporting
name: report-generation
version: 0.1.0
canonical_source: true
phase: P10
description: >
  Canonical report generation methodology. Produces impact-first, factual, redacted
  vulnerability reports from P06-validated findings without speculation.
---

# Phase P10 — Report Generation

## 1. Objective

Deliver a report that an independent reviewer can understand in sixty seconds and
reproduce on the first attempt. P10 formats and argues; it never invents impact.

## 2. Entry conditions

- A finding passed P06 (`zs.schema.validation` with `status: passed`).
- If submitting to a bug bounty program, P09 passed (`zs.rules.submission-gate`).
- `zs.rules.report-quality` and `zs.rules.evidence` are loaded.

## 3. Non-negotiable rules

- **Impact first.** State the security boundary crossed and what changed before any
  technical detail.
- **No speculation.** Never use "could potentially" or claim an unproven chain.
- **Match `zs.core` severity.** Severity follows demonstrated impact, not scanner labels.
- **Clean-state reproduction.** Steps start from a fresh session and name test-account roles.
- **Redacted evidence only.** Verify secrets, cookies, tokens, and third-party personal
  data are masked per `zs.rules.evidence`.
- **Zero placeholders.** Final output must contain no `{field}` or `{{ ... }}` markers.

## 4. Structure and style

Follow `zs.ref.reporting.style` and `zs.ref.reporting.severity`:

- Use the title formula: `<Class> in <Component> allows <Concrete Impact>`.
- Present observed facts in `summary` and `impact`.
- Keep `reproduction` minimal and deterministic.
- Provide actionable `remediation` tied to the root cause.

## 5. Procedure

The orchestration is `zs.workflow.reporting` (`workflows/reporting.yaml`):

```
G01 finding intake -> G02 template draft -> G03 impact and severity review
    -> G04 redaction and placeholder audit -> G05 final bundle
```

Do not skip G04. An unredacted token or leftover placeholder fails the phase.

## 6. Output contract

- Data follows `zs.schema.finding` (`.agents/contracts/finding-schema.yaml`).
- Use the HackerOne, Bugcrowd, or YesWeHack layout defined in
  `zs.ref.reporting.style`. Honor the prompt's choice or ask when requested.
  Default to HackerOne. Use `templates/report.md.j2` for an internal report.
- Evidence artifacts stay bundled with the finding ID using stable filenames.

## 7. Stop conditions

Hold the report and return to P06 or P09 if:

- Any claim in `impact` lacks a P06 observation.
- Reproduction fails from a clean state.
- Evidence still contains unredacted secrets or real user data.
- A template placeholder remains in the rendered output.
