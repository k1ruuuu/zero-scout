---
id: zs.ref.vuln.supply-chain
name: supply-chain-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# Supply Chain Playbook

## Overview

Supply-chain findings concern how third-party code and build inputs enter a product. Separate
exposure, weak development process, and confirmed impact with a controlled boundary.

## Security Model

Registry, CI runner, build artifact, package manifest and deployment target are distinct
trust boundaries. A mutable reference means the artifact is not pinned to reviewed bytes.

## Technical Background

SBOM records dependencies; provenance records how an artifact was built; signing binds
identity to bytes; lockfiles pin transitive versions; reproducible builds allow independent
verification. CI permissions and transitive dependencies expand the trust surface.

### Build integrity and dependency lifecycle

Separate package identity, resolved artifact, source commit and build output. A lockfile records resolution but does not automatically authenticate the contents of every artifact. Use approved registries, immutable references where supported, verification of expected publisher and integrity metadata, and controlled dependency updates. An SBOM describes components; provenance describes how an artifact was produced; signing binds an artifact or statement to an identity under a defined trust policy. They are complementary.

CI/CD should use least-privilege workflow permissions, isolated runners where appropriate, protected branches and review of changes to build logic. Avoid placing credentials in logs or artifacts and use short-lived identities. Evaluate transitive dependencies and vendor advisories by applicability, not by name similarity alone. Review build reproducibility as a separate property from source review.

Local regression and release checks should verify expected lockfile resolution, pinned build references, artifact digests and signature/provenance policy. Record tool versions and non-sensitive metadata. Never publish a test package to a third-party registry or claim a namespace as a demonstration.

### Build and release trust model

A release is a chain of decisions connecting source, dependency resolution, build execution, artifact storage, provenance and deployment. Each stage has an identity and policy. A dependency lockfile records selected versions or artifacts; it does not establish that the publisher, build environment or every resolved artifact is trustworthy. An SBOM records components, provenance describes production of an artifact, and signatures bind statements or artifacts to a trusted identity. None alone proves software is free of vulnerabilities.

Separate mutable references from immutable artifact identity. Pin approved build inputs and verify digests or signatures according to a documented trust policy. Build permissions should reflect the minimum authority needed by a workflow. Protect source review and release approval, constrain third-party automation permissions and avoid placing sensitive values in output artifacts. Reproducible builds can increase confidence in correspondence between source and artifact but depend on controlled inputs.

Dependency maintenance should include ownership, inventory, advisory applicability, supported versions, update review and deployment verification. Transitive dependencies need the same provenance and applicability reasoning as direct dependencies. Private package resolution policy should be documented with the owner, without publishing test packages or interacting with third-party namespaces.

## Classification

CL-SUPPLY (CWE-829/CWE-494) in `zs.ref.taxonomy.registry`; record known-advisory status separately; CL-NDAY is not a candidate class.

## Root Cause

Namespace confusion, mutable build references, unpinned transitive dependencies, excessive
CI permissions and unverified artifacts.

## Preconditions

Authorized repository and registry metadata, pinned commit, and no package publishing or
namespace claim. Active tests can affect unrelated systems and need explicit written scope.

**Phase boundary:** P04 is read-only and limited to authorized source/configuration review or already supplied redacted observations. State-changing checks, if required, are P06 only, with explicit written authorization, isolation, owner review and cleanup obligations. No live exploitation, credential reuse, real user data or destructive activity is authorized by this playbook.

## Security Controls

Scoped private registries, SHA-pinned actions, signed artifacts, lockfiles, reproducible
builds, least-privilege CI tokens and SBOM review.

### Release assurance matrix

| Stage | Design requirement | Evidence | Offline regression |
|---|---|---|---|
| Source | Approved change and review policy | Commit and approval metadata | Expected review policy checks |
| Resolution | Approved registries and pinned artifacts | Lockfile and registry policy | Synthetic dependency resolution assertions |
| Build | Narrow workflow authority and isolated inputs | Workflow configuration | Approved permission policy tests |
| Artifact | Expected identity and digest | Build manifest and artifact metadata | Digest match using synthetic artifact |
| Provenance | Trusted builder and source binding | Attestation policy and statement | Mock verification policy tests |
| Deployment | Approved artifact and version | Deployment inventory | Expected artifact identity matches release |

A mutable tag reviewed once remains mutable. A signature without a trust decision is incomplete evidence. Do not conflate a build hygiene observation with demonstrated compromise.

## Evidence Requirements

Show the manifest reference, resolved artifact, provenance or signature state and the trust
boundary crossed. A reviewed mutable tag remains a lead, not a closed issue.

### Control-assurance interpretation

Signature verification, provenance, inventory and deployment identity prove different properties. Assess the owner's release records and approved trust policy without manipulating build or package resolution. An unverified trust claim remains a gap, not evidence of compromise. See zs.ref.controls.lifecycle and `zs.ref.controls.evidence`. These references do not authorize overcoming protections. In legacy lookup tables, a kill criterion is only valid with independent evidence of the assessed hypothesis; a blocked or identical response alone is inconclusive.

## False Positive

A typosquat that is not actually resolved; a private scope correctly configured; an artifact whose identity and intended trust policy are independently verified for the specific integrity claim. A valid signature does not rule out other supply-chain defects.

## False Negative

Transitive dependencies may be resolved at build time; provenance may be stored outside the
repository; a mirror may change resolution.

## Impact Analysis

State which build or runtime asset could be influenced and whether a confirmed artifact
reached the deployment path.

## Lab Case Studies

- Internal package name resolvable from a public registry in an isolated lab: exposure.
- Action referenced by mutable tag: process weakness pending artifact proof.
- Unsigned artifact deployed from a lab pipeline: confirmed trust-boundary failure.

## Remediation

Pin and sign, scope registries, reduce CI permissions and generate an SBOM per build.

## Regression Testing

Rebuild with pins and verify provenance, signature and lockfile stability.

### Remediation and judgment

An invented project publishes an approved artifact with a recorded digest, but its build provenance is absent. That is a provenance control gap if required by owner policy, not proof that the artifact was altered. Establish the required trust chain, scope release credentials and verify approved artifact identity. For an advisory, establish package provenance and deployment applicability before attributing a vulnerability. Retain evidence of review and rollback readiness.

Reference: [NIST SP 800-218 SSDF v1.1](https://csrc.nist.gov/pubs/sp/800/218/final), especially PO (prepare), PS (protect), PW (produce) and RV (respond) practice groups. These are lifecycle practices, not evidence of compliance.

## References

MITRE CWE, NIST SSDF, GitHub Security Advisories.

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Dependency confusion | Internal package name in public registry | Integrity: build resolves attacker-controlled package | Check published names from public metadata only | Scope locked to private registry |
| Unpinned CI action | Action reference by mutable tag | Integrity: workflow can change without review | Read pinned workflow in authorized repository | SHA-pinned; a reviewed mutable tag is still a lead |
| Build artifact leakage | Source map, `.env`, `.git`, CI log | Tenant: secret or internal route disclosed | Read only within authorized scope | Verified absence of the protected data or unintended disclosure claimed; no live secret alone does not establish all data are public |
| Typosquat dependency | Similar package name in manifest | Integrity: wrong package installed | Compare name with official documentation | Package verified and benign |

Never publish a package or claim a namespace to test this class. Supply-chain actions can
affect unrelated systems; any active test needs explicit written authorization.
