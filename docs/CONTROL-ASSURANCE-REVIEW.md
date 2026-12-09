# Knowledge Base control-assurance review

Base: `cefb9bef7b1b209b2254bc7f654af1dd95ae794ccd687ee1846fffc912d00c73`.
Review date: 2026-12-09. This is an author-side targeted review, not independent certification.

## Scope and method

Reviewed the fifteen vulnerability/methodology references' classification, evidence, false
positive/negative and remediation sections, the new control references, and the P04/P05/P06
documentation and candidate contract. Corrected identified contradictions and added control
context in all fifteen. The scope does not include exhaustive provider-specific verification,
all repository scripts, all external citations, or native host execution.

## Findings addressed

| Area | Defect | Correction |
|---|---|---|
| Adaptive/hypothesis rule | Identical observations automatically kill hypotheses | Inconclusive without independent contradiction; stop active interaction on block |
| WAF | No dedicated control reference | Explain edge policy, control limitations, virtual patching and owner evidence |
| Candidate contract | Control outcome conflated with lifecycle | Optional separate outcome and evidence reference; unresolved cannot kill/promote |
| Web | Generic error or identical result used as kill criterion | Require independent policy evidence |
| Authentication | Email delivery treated as expiry enforcement; absence of token patterns as assurance | Issuer policy and reviewed generation/lifecycle |
| Authorization | Owner-only remediation excluded legitimate sharing | Resource/action/subject policy and sharing semantics |
| Crypto | Repeated nonce treated as harmless under uniqueness requirement | Key-specific primitive contract; correct digest/signature/AEAD semantics |
| Race | Definition restricted to shared-state read before commit | Ordering-dependent correctness, independent control guarantees |
| Network | Protected data read treated as sole boundary proof | Claim-specific integrity/authentication/configuration evidence |
| IoT | Local-only network isolation treated as authentication | Approved local threat model and independently verified policy |
| Cloud | Public read and write grouped | Independent intended permissions |
| Deserialization | XML external resolution included as object reconstruction root cause | Distinct class and trust contract |
| Supply/IoT/cloud/advisory | CL-NDAY could be read as candidate class | Publication metadata only |
| All 15 | Missing control-specific uncertainty interpretation | Domain-specific owner-evidence guidance |

## New reference set

Seven documents under references/security-controls/ consolidate the originally proposed topics
rather than adding shallow placeholder documents. The authored material synthesizes mechanisms,
control ownership, evidence matrices, limits, remediation and synthetic case judgments.
No operational evasion instructions, payload lists, or active testing tools are added.

Sources checked for the new material include RFC 9110, RFC 9112, RFC 6585, OWASP CRS,
OWASP Virtual Patching, OWASP MASVS RESILIENCE, NIST SP 800-53A Rev. 5, NIST SSDF v1.1
and NIST SP 800-38D. Living source pages are not frozen snapshots.

## Remaining gaps

- The Advanced rubric requires each dimension to meet level 4 independently; author review and
  structural checks cannot establish that result. All existing vulnerability references still
  target level 4. New control references use the same applicable dimensions.
- Individual class, framework, provider and version-specific control mappings are incomplete.
  Legacy lookup rows still require further expert review; the new general caveat is not an
  exhaustive correction of every row.
- Control metadata fields are optional for backward compatibility. A reference string is not
  proof of artifact authenticity, and the validator cannot detect every omitted observation.
  It does not validate the truth of a human-written disposition.
- New cases are worked examples with visible answers; not held-out agent evaluation.
- No claim that AI reasoning improved by a measured factor; independent model baseline,
  held-out results and independent technical review are still required.
- Native host tests and deployment tests were not performed in this review.

Run `bash scripts/checks.sh` for repository checks. Record CI results against the tested
commit separately from the technical review. No changes to authorization or active
test permissions are implied by this knowledge update.
