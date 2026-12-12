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
12. Real-world Case Studies — published actual vulnerability, incident, assessment or regulatory record (legacy heading: Lab Case Studies)
13. Remediation — root-cause fix
14. Regression Testing — post-fix verification
15. References — official sources and versions

Depth targets are in `references/standards/COVERAGE-MATRIX.yaml`. This structure improves
reasoning; it does not by itself guarantee technical accuracy.

## Advanced acceptance criteria

Level 4 is a human-reviewed content quality target, not OWASP ASVS Level 4 (ASVS uses its
own verification levels). A playbook should demonstrate the following independently:

| Dimension | Advanced acceptance criterion |
|---|---|
| Technical background | Explains mechanisms, trust assumptions, and multiple implementation contexts |
| Control design | Names control ownership, enforcement location, limitations, and design tradeoffs |
| Classification | Separates root cause, class, symptom, and publication status; avoids unsupported CWE assignments |
| Evidence | Defines expected policy, positive/negative evidence, uncertainty and deployment applicability |
| Remediation | Corrects the responsible control and preserves legitimate functionality |
| Regression | Provides documented correction evidence and local control assertions, with no invented case histories or live target activity |
| Sources | Uses authoritative, versioned guidance; maps specific claims to relevant provisions when verified |

Rate each dimension 0 (absent), 1 (introductory), 2 (foundational), 3 (intermediate),
4 (advanced), or 5 (expert). Require every dimension to reach at least 4 before claiming
Level 4 for an individual playbook. Record reviewer, commit, source edition, outstanding
uncertainty and review date. Structural checks are only a necessary condition.

The matrices added to the playbooks are control coverage guidance. They do not authorize
additional testing, prescribe live-target probes or claim that a reviewed system is secure.
For model evaluation, use held-out synthetic evidence, independent reviewer labels, and
score incorrect findings, unsupported conclusions and missed uncertainty separately.

## Case provenance policy

Use documented public records for new and revised playbooks, not fabricated scenarios. State the record ID, source, record type, relation to the topic, facts and unknowns. Distinguish reported vulnerability from confirmed exploitation. Label related examples. Cite publisher or authority evidence for actual incidents and fixed versions. Never invent patch, deployment or test results. Case sourcing is distinct from independent technical review and Level 4 achievement. Local regression and evaluation fixtures are tests, not historical case studies.
