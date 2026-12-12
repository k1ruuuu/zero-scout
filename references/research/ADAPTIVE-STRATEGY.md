---
id: zs.ref.research.adaptive
name: adaptive-strategy-method
version: 0.1.0
canonical_source: true
---

# Adaptive Strategy Method

Use this reference when a hypothesis fails. The goal is to learn, not to keep probing.

## Decision order

1. Did both contexts behave the same? Record inconclusive unless independent evidence disproves the hypothesis.
2. Did a response differ without crossing a boundary? Reclassify from
   `zs.ref.vuln.index`.
3. Is one assumption untested? Change only that assumption, once.
4. Does a source lead disagree? Re-run correlation before choosing again.
5. Is evidence inconclusive? Add a control artifact with read-only observation.
6. Is scope unclear? Stop.

## Control assessment boundary

Stop active interaction on blocking or unwanted activity. Do not vary techniques to defeat a protection. Review owner-supplied records using `zs.ref.controls.evidence`; distinguish a control decision from a vulnerability verdict. No blocked or inconclusive observation alone supports promotion or killing a candidate.

## Pivot options

| Pivot | When |
|---|---|
| Different vulnerability class | Signal supports another boundary |
| Source-led review | P05 lead offers a concrete call path |
| Different surface | Current surface has no testable boundary |
| Park candidate | Evidence is insufficient but the idea is not disproven |
| Terminate branch | Scope, authorization or budget exhausted |

## Anti-patterns

- Replaying the same payload after a failed attempt.
- Raising PoC tier to make an impact appear.
- Treating an error message as proof of a boundary.
- Switching to a higher-impact target without a new grant.

The rule is `zs.rules.adaptive-strategy`; P06 still owns validation and severity.
