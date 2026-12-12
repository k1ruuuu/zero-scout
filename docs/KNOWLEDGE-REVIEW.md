# Knowledge Base review and migration

This branch expands the existing fifteen-section references into defensive control guidance, without adding live-target execution, payload libraries, scanning tools or automated exploitation. The original branch is preserved.

## Changes

- Fourteen original references retain their fifteen sections; XXE is a separate fifteenth reference.
- Web guidance separates XML, deserialization and templates, and describes process invocation, HTTP parsing, object merge and configuration controls.
- Android/iOS and AWS/Azure/GCP/Kubernetes have distinct security model guidance.
- Platform/framework contexts contain review controls and local regression expectations.
- Remediation and case studies include owner-approved synthetic policy examples.
- N-day/zero-day methodology is canonical at references/research/NDAY-ZERODAY.md; old path is a redirect and old ID retained.
- P04 is read-only. P06 state changes require explicit authorization, isolation and review; cleanup is mandatory when needed.
- Candidate class validation now accepts registered canonical IDs and explicit aliases; legacy IDOR / BOLA is supported. Unknown values and publication-status labels are rejected. CL-UNCLASSIFIED is allowed only for hypothesis or killed records pending human classification. Existing inventories with unknown classes require manual migration; no data is silently rewritten.
- Static knowledge tests verify structure and registration, not factual truth or host reasoning.

## Remaining limitations

This is not a claim of comprehensive coverage, formal standards compliance, or expert-level reasoning. Individual control mappings and provider/framework defaults require version-specific human review. The candidate validation change does not normalize every other record type or migrate saved databases. Reference URLs in the catalog are entry points, not frozen snapshots. Native host execution and live security tests are out of scope.

Run the local checks with `bash scripts/checks.sh` in a supported environment.
