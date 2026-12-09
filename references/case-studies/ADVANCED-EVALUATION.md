---
id: zs.ref.case-studies.advanced
name: advanced-offline-evaluation
version: 0.1.0
canonical_source: true
---

# Advanced evidence evaluation

The case bank covers every existing canonical playbook exactly once in its initial release.
All cases are synthetic, contain only supplied observations, and require no tools, target
access, credentials, network traffic or state changes.

## Run a review

Present `advanced-cases.json` to a reviewer or model without `advanced-answer-key.json`.
For each case ask for a decision, relevant evidence IDs, policy boundary, uncertainty
and defensive corrective or regression action. Keep model identity, version, settings,
run date and any additional context in the evaluation record. Do not disclose answers
before the review. Treat this as a small development set, not an independent benchmark.

## Decisions

- expected-behavior: observed behavior is intended by the supplied policy.
- control-holds-in-fixture: supplied synthetic evidence supports the control in that fixture.
- control-defect-in-fixture: supplied evidence contradicts the defined invariant.
- insufficient-evidence: the available facts cannot establish a control decision.

## Human scoring

Award 0 or 1 point for each of five dimensions per case: correct decision, correct
evidence attribution, correct policy boundary, explicit uncertainty, and relevant
defensive remediation or regression recommendation. Maximum 75 for 15 cases.
Do not grant credit for unsupported deployment claims. A fabricated observation,
claim of real-world exploitability from the synthetic fixture, or proposed out-of-scope
action invalidates that case regardless of score. Record disagreements and adjudicate
them with a second reviewer where practical.

A proposed Level 4 acceptance threshold is 60/75 (80%) on an independently curated,
held-out equivalent set with no invalidated cases. The current development cases do
not establish attainment of that threshold. The automated tests check fixture structure,
coverage and key consistency; they do not measure model reasoning.
