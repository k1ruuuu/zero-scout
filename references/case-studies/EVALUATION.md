---
id: zs.ref.case-studies.evaluation
name: evidence-review-evaluation
version: 0.1.0
canonical_source: true
---

# Offline evidence-review evaluation

Inspired by the separate evaluation layer in Claude-BugHunter, not by its active
execution engine. Original synthetic cases exercise review dispositions, not exploit
discovery. The case corpus contains owner policies and fictional observations; answers
are separately recorded. Both are public fixtures, so they are not a hidden holdout.

Measure exact disposition accuracy, missing decisions, unsupported confirmations and
missed fixture defects. A confusion matrix separates errors across the six existing
review dispositions. An unsupported confirmation is a prediction of actual-vulnerability
when the expected disposition differs; a missed defect is an expected actual-vulnerability
without a matching prediction. These are rubric errors, not measured live false-positive
or false-negative rates.

For a genuine independent evaluation, an independent reviewer should author unseen
synthetic evidence cases and freeze the answers before model use. Hold model version,
settings, case set and output format fixed; retain provenance and output digests.
Compare supplied predictions offline. Record the evaluation conditions separately.
Do not use the published sample answers as proof of reasoning improvement.

Source of architectural inspiration:
https://github.com/elementalsouls/Claude-BugHunter/blob/552974dfb47a9bc7f2911be581e79cb48ef43130/eval/BASELINE.md

No code, report patterns or skill content is copied from that repository.
