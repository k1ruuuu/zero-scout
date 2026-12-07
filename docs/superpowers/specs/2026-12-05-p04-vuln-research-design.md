# Zero-Scout P04 — Vulnerability Research — Design Spec

- **Status:** approved (2026-12-05)
- **Depends on:** P03 (surface map); P05 source audit is an optional input
- **Scope:** methodology, hypothesis discipline, four domain playbooks, workflow,
  candidate contract, deterministic validator, tests

## 1. Objective

Turn a P03 surface map into classified candidates with explicit hypotheses and observed
evidence. P04 does **not** produce reportable findings — that authority belongs to P06
validation.

## 2. Decisions

- **Class-based playbooks**, covering the four domains in the original scope: web,
  network/Internet, mobile (Android/iOS), and IoT.
- **Hypothesis discipline is a canonical rule.** A candidate is a labeled hypothesis until
  observation upgrades it; it is never a finding at this stage.
- **No exploit runner.** Probes are described as safe, one-variable, differential
  observations. Executable code only validates candidate files locally.
- **No duplication with P06.** P04 records observation and boundary; P06 owns minimal PoC,
  reproducibility, and the seven-question gate.

## 3. Deliverables

| ID | File | Purpose |
|---|---|---|
| `zs.phase.vuln-research` | `skills/zero-scout/phases/P04-vuln-research.md` | Canonical research methodology |
| `zs.rules.hypothesis-discipline` | `skills/zero-scout/rules/HYPOTHESIS-DISCIPLINE.md` | Hypothesis labeling and kill criteria |
| `zs.ref.vuln.index` | `references/vuln/CLASS-INDEX.md` | Surface-to-class routing |
| `zs.ref.vuln.web` | `references/vuln/WEB.md` | Web application class playbook |
| `zs.ref.vuln.network` | `references/vuln/NETWORK.md` | Network/Internet class playbook |
| `zs.ref.vuln.mobile` | `references/vuln/MOBILE.md` | Android/iOS class playbook |
| `zs.ref.vuln.iot` | `references/vuln/IOT.md` | IoT class playbook |
| `zs.workflow.vuln-research` | `workflows/vuln-research.yaml` | V01-V06 orchestration and gates |
| `zs.schema.candidate` | `.agents/contracts/candidate-schema.yaml` | Candidate contract |
| — | `templates/candidate.md` | Candidate presentation shape |
| — | `integrations/contracts/vuln-probe.yaml` | Future probe tool contract |
| — | `scripts/zero_scout/candidates.py` | Candidate validator |
| — | `tests/test_vuln_research.py` | Coverage |

## 4. Data flow

```
P03 surface map -> class hypothesis -> safe differential probe -> observation
    -> zs.schema.candidate -> P06 validation
P05 source audit (optional) --------^
```

## 5. Validator behavior

`python3 -m zero_scout candidates <file>` checks top-level fields, per-candidate fields,
enum values, duplicate IDs, forbidden secret-like fields, that `killed` candidates carry a
reason, and that `promoted` candidates carry a `validation_ref` from P06. No target is
contacted.

## 6. Verification

- Existing 48 tests remain green.
- New tests cover schema/template parity, workflow references, phase status, playbook
  IDs, hypothesis rule, CLI behavior, and that no playbook is described as a finding.

## 7. Non-goals

- No exploit payloads, credential attacks, or scanning code.
- No report generation (P10) and no validation gate (P06).
