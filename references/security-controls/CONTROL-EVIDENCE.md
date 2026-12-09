---
id: zs.ref.controls.evidence
name: evidence-control-assurance
version: 0.1.0
canonical_source: true
---

# Control Effectiveness, Response Analysis and Evidence Quality

## Security model and assessment units

A control claim must specify owner policy, decision subject, resource, operation, relevant deployment and time. Assess design adequacy separately from implementation and observed operation. NIST assessment practice distinguishes examination of artifacts, interviews and testing; no single artifact is automatically conclusive. In this module testing means owner-maintained local synthetic regression, not attempts against a protected service.

The outcome of an observation and lifecycle status of a vulnerability candidate are separate. A control block can coexist with a source defect. An unresolved observation is not a vulnerability confirmation, not evidence of absence, and not an invitation to continue active testing.

## Evidence decision table

| Supplied observation | Permissible label | Limitation / owner action |
|---|---|---|
| HTTP refusal with no layer attribution | suspected-filtering only if corroborating indicators exist; otherwise inconclusive | Request owner-side evidence |
| Correlated policy decision denies the assessed operation | blocked-by-control | Stop active interaction; record bounded outcome |
| Identical responses, missing downstream evidence | inconclusive | Do not infer absence |
| Documented intended sharing with matching observed policy | expected-behavior | Restrict conclusion to this scope |
| Independently verified path absent in assessed configuration | not-reachable | Restrict to pinned build/environment |
| Hypothesis contradicted by adequate evidence | false-positive | Record reason and evidence |
| Missing authorization | authorization-required | Stop; no additional active interaction |
| Local evidence demonstrates policy violation | local-policy-violation | Explicitly label local context; not a production finding |

A control decision can be positive evidence about that control while leaving a different hypothesis unresolved. When a candidate records `control_observation`, also record `control_evidence_ref`. Unresolved, blocked, authorization-required and local-only outcomes must remain hypotheses. Expected-behavior and false-positive may be killed with independent evidence and notes. A candidate must not be promoted from an unresolved observation alone. Historical records without these optional fields are still accepted, and a metadata reference is not proof of artifact authenticity. All existing validation requirements remain mandatory. A local synthetic case must not be represented as production evidence.

## Response semantics and uncertainty

HTTP 403 is a refusal, 406 concerns unacceptable response representations, and 429 signals excessive requests under a rate policy. These meanings do not identify a WAF. A 200 status with an empty response can be legitimate. A timeout has multiple possible causes. Do not derive operational probes or retry sequences from status codes. Stop on blocking or unexpected restrictions and use already supplied records. Attribution should correlate sanitized event identifiers, timestamps, policy revision and decision provenance. Do not store live credential material.

## Quantitative control evaluation

For an owner-labeled offline corpus, define positive as policy-prohibited; predicted positive means the control denies. True positive is correct denial, false positive denies permitted data, true negative permits legitimate data and false negative allows policy-prohibited data. Recall = TP/(TP+FN); false-positive rate = FP/(FP+TN); precision = TP/(TP+FP). An empty denominator is undefined, not perfect performance. Report counts, corpus selection, version, coverage limitations and unresolved cases separately. Never extrapolate offline metrics to live exploitability or to an AI agent's capabilities.

## Worked synthetic judgment

An offline corpus contains 10 approved legitimate decisions and 10 owner-labeled prohibited decisions. A model control denies 9 prohibited and 2 legitimate, permits 1 prohibited and 8 legitimate. Recall is 90%, false-positive rate 20%, precision 9/11 or 81.8%. This is a local policy-assurance result, not proof about a deployed WAF. The owner should examine legitimate-case regressions and underlying application controls; no policy avoidance procedure is implied.

## Remediation and regression

Record explicit uncertainty, scope and control evidence. Verify valid behavior and intended denials under the same owner-approved policy revision. Record both source-design and deployment-equivalence gaps. Use independent case labels and preserve an audit trail rather than rewriting earlier observations to appear successful.

## References

- [RFC 9110 sections 15.5.4 and 15.5.7](https://www.rfc-editor.org/rfc/rfc9110.html).
- [RFC 6585 section 4](https://www.rfc-editor.org/rfc/rfc6585.html#section-4).
- [NIST SP 800-53A Rev. 5](https://csrc.nist.gov/Pubs/sp/800/53/a/r5/final), assessment methods; release 5.2.0 is noted on the publication page.
- [NIST RMF assessment step](https://csrc.nist.gov/projects/risk-management/about-rmf/assess-step).
