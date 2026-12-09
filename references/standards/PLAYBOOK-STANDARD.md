---
id: zs.ref.standards.playbook
name: playbook-content-standard
version: 0.1.0
canonical_source: true
---

# Playbook Content Standard

Every vulnerability playbook uses these fifteen sections in order. A short lookup table may
precede them, but it is not a substitute for the reasoning material.

1. Overview — definition and context
2. Security Model — boundary and trust model
3. Technical Background — underlying mechanism
4. Classification — CWE and related categories
5. Root Cause — the underlying defect
6. Preconditions — conditions required to test
7. Security Controls — controls that should hold
8. Evidence Requirements — proof needed
9. False Positive — common wrong conclusions
10. False Negative — limits of observation
11. Impact Analysis — impact tied to evidence
12. Lab Case Studies — synthetic isolated examples
13. Remediation — root-cause fix
14. Regression Testing — post-fix verification
15. References — official sources and versions

Depth targets are in `references/standards/COVERAGE-MATRIX.yaml`. This structure improves
reasoning; it does not by itself guarantee technical accuracy.

## Level 4 — advanced content acceptance

Assess each canonical playbook independently. A target of 4 is not an achieved rating.

| Dimension | Required content |
|---|---|
| Mechanisms | Distinct security mechanisms, trust assumptions and control ownership |
| Assurance | Control-specific rationale, artifacts and regression expectations |
| Evidence | Positive and negative controls, explicit missing evidence and deployment limitations |
| Application | Worked synthetic cases and clear decision reasons |
| Remediation | Root-cause control, legitimate functionality preserved, local regression contract |
| Source quality | Authoritative reference, edition or dated evaluation and precise scope of mapping |

The advanced assurance sections complement the original 15 sections; do not duplicate entire
playbooks or infer compliance. A reviewer should verify factual accuracy, distinguish
configuration gaps from demonstrated violations, and record any remaining coverage gaps.
The offline case bank checks documentation consistency; it does not execute a host model.
See the [advanced evaluation protocol](../case-studies/ADVANCED-EVALUATION.md).
