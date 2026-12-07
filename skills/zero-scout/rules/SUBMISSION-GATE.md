---
id: zs.rules.submission-gate
name: submission-gate
version: 0.1.0
canonical_source: true
applies_to: [zs.core, zs.phase.bug-bounty]
---

# Submission Gate

## Rule

A validated finding is submittable only when the program allows it, the root cause is not
a duplicate, evidence is clean, and the severity claim matches demonstrated impact.

## Required checks

- [ ] Finding passed P06 (`zs.rules.validation`).
- [ ] Asset and vulnerability class are in scope under the current program terms.
- [ ] Root cause was checked for duplicates and merged if part of one chain.
- [ ] Evidence is redacted and contains no real user data (`zs.rules.evidence`).
- [ ] Severity argument states observed impact and boundary crossed, with no speculation.
- [ ] Human review confirmed before submission.

## Reject or withdraw when

- The asset is out of scope, third-party, or explicitly excluded.
- The issue is informational or lacks a demonstrated security boundary.
- The finding depends on an unproven chain or a theoretical risk.
- Another finding already covers the same root cause without a new boundary.
- The program prohibits the test method used.

## Status rules

- `draft` — triage in progress.
- `ready` — gate passed and `severity_argument_ref` recorded; ready for P10.
- `submitted` — sent by an operator with `submitted_ref` recorded.
- `rejected` — closed by triage or gate; reason recorded in `notes`.
- `withdrawn` — pulled by the researcher before or after review.

## Boundary with P10

This rule decides *whether* to submit. P10 decides *how* the report is written.
