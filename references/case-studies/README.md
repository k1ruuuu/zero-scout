# Case Studies

Case studies are synthetic, isolated-lab examples. They illustrate reasoning, not real
targets, and must never include customer data or live credentials.

## Template

- Target shape and authorized scope
- Boundary and invariant under test
- Observation and control artifact
- Decision: confirmed, killed, or insufficient evidence
- Remediation and regression check

Add new cases only when they teach a distinct reasoning step.

## Worked synthetic review cases

All evidence below is invented for reasoning exercises, not a reproduction instruction. The expected policy is supplied by the fictitious application owner.

| Case | Supplied evidence and expected policy | Review decision | Corrective action and regression |
|---|---|---|---|
| Shared project | Owner and collaborator can read the same synthetic record; policy explicitly grants both access | Expected behavior, not IDOR | Preserve collaboration test and test unrelated identity denial |
| Tenant export | Local integration fixture shows unrelated synthetic tenant record included; owner policy denies it | Authorization defect in the fixture | Apply tenant constraint and assert every exported record belongs to authorized tenant |
| Parser policy | Source config shows external resolution setting but deployment parser version is unknown | Insufficient evidence, not confirmed XXE | Determine effective parser configuration; add local resolver-disabled regression |
| Session revocation | Fixed-clock test shows revoked synthetic session rejected; legitimate active session accepted | Control holds for tested context | Keep revocation and renewal tests |
| Cloud storage | Owner policy intentionally exposes public brochure; no confidential content or unintended write grant supplied | Expected behavior on supplied evidence | Keep data classification and public-read approval; verify intended write restriction through policy checks |
| Advisory | Package banner matches advisory, but vendor backport evidence is missing | Insufficient evidence | Establish package provenance and deployment patch state |
| Transaction | Local deterministic test records two ledger effects for an operation specified as single-use | Invariant violation in fixture | Enforce atomic transaction and assert a single committed effect |
| Mobile | Synthetic log includes mock sensitive session field; release configuration not supplied | Insufficient deployment evidence; local confidentiality risk in fixture | Remove sensitive logging and verify release-build tests |

## Review protocol

For every case, record the expected policy, artifact provenance, observed facts, unverified assumptions and reviewer decision. Do not promote a finding based solely on a matching class label. Include positive and negative controls; do not convert these examples into live-target instructions. A case can demonstrate a reasoning principle without proving a real deployment vulnerable.

## Maintenance

Add a case only when it teaches a distinct decision or regression invariant. Prefer synthetic data and local unit/integration fixtures; no external network, credentials, customer data or real transactions.

## Executable local control examples

The repository includes `tests/test_advanced_control_examples.py`. These tests exercise
small synthetic policy and data models: authorization decisions, session expiry, field
selection, money precision, ledger uniqueness, document-shape constraints, network policy
decisions, mobile sharing policy, release identity and patch applicability. They are
educational regression examples only. They do not run a real application, initiate network
traffic, test exploitability, or demonstrate that an AI agent follows the playbooks.

For a real review, an owner should implement equivalent regression assertions in the
application's own test suite and provide the relevant configuration, build and policy
provenance. Do not infer deployment security from a toy model.
