---
id: zs.rules.validation
name: finding-validation
version: 0.1.0
canonical_source: true
applies_to: [zs.core]
---

# Finding Validation

A candidate becomes a finding only after passing all seven questions. Answer from
observation, not expectation. Record the evidence next to each answer.

## The seven questions

1. **Scope** — Is the asset and the tested behavior inside written authorization?
2. **Reproducibility** — Can the behavior be reproduced from a clean state with a minimal
   PoC, at least twice?
3. **Boundary** — Which security boundary is crossed (authentication, authorization,
   tenant isolation, data integrity, availability, or money)?
4. **Impact** — What concretely changes for the owner or another user? Quantify where
   possible.
5. **Attacker position** — Can this be triggered from a position an attacker can actually
   hold?
6. **Assumptions** — Are all claims observed rather than inferred? List and verify each
   assumption.
7. **Evidence** — Is the evidence redacted, timestamped, and sufficient for an independent
   reviewer to repeat?

## Kill criteria

Kill the candidate if any answer is "no", or if:

- Impact depends on a chain whose final link is unproven.
- The only outcome is a model-generated explanation of what "should" happen.
- The behavior is intended functionality with no boundary crossed.
- A client-side-only issue has no effect on other users or the server.
- Reproduction relies on a modified local environment rather than the live target.
- The same primitive was already reported; treat as duplicate unless materially new.

## Confidence labels

- **Confirmed** — reproduced, boundary shown, impact observed, evidence complete.
- **Strong** — reproduced and boundary shown; impact reasoned but not fully measured.
- **Speculative** — not reproducible or boundary unclear. Not reportable.

Only `confirmed` is submittable. `strong` requires additional validation work before
submission. `speculative` is discarded or parked for later research.

## Pre-submission checklist

- [ ] Minimal PoC works twice from a clean state.
- [ ] Impact statement is a fact, not a possibility.
- [ ] Evidence is redacted and labeled.
- [ ] Severity matches demonstrated impact.
- [ ] Report contains no placeholder text.
