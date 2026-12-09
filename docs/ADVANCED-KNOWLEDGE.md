# Advanced Knowledge Base iteration

## Scope

This iteration expands all 15 canonical playbooks while preserving their reference IDs,
15-section structure and the original N-day redirect. It focuses on defensive architecture,
control ownership, evidence quality, secure implementation and offline regression
expectations. It does not add target testing, payload collections, scanners or exploit
automation.

## Verification

The coverage matrix now targets Level 4 for all entries. Each playbook has advanced
mechanism, control-assurance, worked case and acceptance subsections. The case bank
contains one synthetic case per playbook, with a separate answer key and human review
rubric. The added regression tests demonstrate narrow local design properties: project
permissions, session lifecycle, price authority, idempotent ledger state, text encoding,
schema projection and mocked resource selection. These are educational examples, not
tests of deployed applications, and do not establish complete control coverage.

## Reference traceability

Selected baselines are ASVS 5.0.0, WSTG 4.2, API Security Top 10 2023, NIST SP 800-218
SSDF 1.1, RFC 9112 and RFC 8725. Specific relevant identifiers include:

| Reference | Scope | Playbooks |
|---|---|---|
| API1:2023, API3:2023, API5:2023 | Object, property and function authorization risk categories | API, AUTHZ-IDOR |
| API2:2023 | Authentication risk category | API, AUTH-SESSION |
| API4:2023, API6:2023 | Resource use and business flow risk categories | API, BUSINESS-LOGIC |
| API7:2023, API8:2023, API9:2023, API10:2023 | SSRF, configuration, inventory, API consumption risk categories | API, WEB |
| MASVS-STORAGE-1, MASVS-STORAGE-2 | Local data protection and leakage prevention | MOBILE |
| RFC 9112 | HTTP/1.1 message semantics | WEB, NETWORK |
| RFC 8725 | JWT implementation BCP | AUTH-SESSION, CRYPTOGRAPHY |
| SSDF 1.1 | Secure software lifecycle guidance | CLOUD-INFRA, IOT, SUPPLY-CHAIN, NDAY |

Official sources:
- https://api-security.owasp.org/editions/2023/en/0x11-t10/
- https://mas.owasp.org/MASVS/05-MASVS-STORAGE/
- https://asvs.owasp.org/downloads/
- https://wstg.owasp.org/v4.2/
- https://www.rfc-editor.org/rfc/rfc9112.html
- https://www.rfc-editor.org/rfc/rfc8725.html
- https://csrc.nist.gov/pubs/sp/800/218/final

These mappings are selected context, not a complete control-level crosswalk or a compliance
claim. Use the applicable version and exact requirement text when assessing an actual system.

## Acceptance

Run `bash scripts/checks.sh`. Review the content with a domain specialist, and run
the documented held-out evaluation before claiming Level 4 reasoning. Automated test
success cannot demonstrate technical truth, complete standards coverage or host behavior.
Keep outstanding gaps explicit; this is an advanced-target iteration, not a certification.
