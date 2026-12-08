---
id: zs.ref.research.advisory
name: advisory-analysis
version: 0.1.0
canonical_source: true
---

# Advisory Analysis

N-Day and 0-Day are publication states, not vulnerability classes. Use this methodology
with a concrete class from `zs.ref.taxonomy.registry`.

## Fields

- CVE or advisory identifier and its publication date.
- CWE and affected component/version range.
- Fixed version and whether a backported patch exists.
- Preconditions: configuration, feature flag, build option, privilege.
- Reproducibility in the tested environment.
- Disclosure status and reporter credit where applicable.

## Applicability gate

A published advisory is a lead until all of these hold: the target runs the affected
component, the affected code path is reachable, the vulnerable configuration is present,
and the fix is absent. Unknown patch state is `insufficient evidence`, not a kill.

## Disclosure

Follow the program's responsible disclosure terms. Do not publish exploit details before
the agreed window. Keep evidence redacted and local.
