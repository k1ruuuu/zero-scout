---
id: zs.rules.adaptive-strategy
name: adaptive-research-strategy
version: 0.1.0
canonical_source: true
applies_to: [zs.core, zs.phase.vuln-research]
---

# Adaptive Research Strategy

## Rule

A failed hypothesis changes the next action. Repeating the same payload with the same
assumptions is not research.

## Failure classification

| Observation | Meaning | Next action |
|---|---|---|
| Both contexts behave identically | The proposed boundary is absent | Kill the hypothesis and choose a different class |
| Response differs but no boundary crossed | Wrong class or wrong signal | Revise the hypothesis using `zs.ref.vuln.index` |
| Result depends on one untested assumption | Assumption is the gap | Change only that assumption and retry once |
| Source lead contradicts the behavior | Runtime and code disagree | Correlate with P05 again; do not pick a winner |
| Evidence is missing or inconclusive | Observation failed, not the hypothesis | Collect a control artifact; stay read-only |
| Scope or authorization is unclear | Testing must stop | Stop and ask; never widen scope to continue |

## Attempt budget

- At most two observations per hypothesis with an unchanged assumption.
- After two failures, pivot class, consult a source lead, or park the candidate.
- Escalating a PoC tier is not an allowed reason to force a success.

## Logging

Record the failed assumption, the classification, the chosen next action, and its reason in
the candidate notes. A repeated identical attempt without a logged revision is a process
failure, not persistence.
