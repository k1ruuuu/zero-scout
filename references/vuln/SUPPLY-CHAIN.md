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

## Classification

CL-SUPPLY (CWE-829/CWE-494) in `zs.ref.taxonomy.registry`; attach CL-NDAY for a known advisory.

## Root Cause

Namespace confusion, mutable build references, unpinned transitive dependencies, excessive
CI permissions and unverified artifacts.

## Preconditions

Authorized repository and registry metadata, pinned commit, and no package publishing or
namespace claim. Active tests can affect unrelated systems and need explicit written scope.

## Security Controls

Scoped private registries, SHA-pinned actions, signed artifacts, lockfiles, reproducible
builds, least-privilege CI tokens and SBOM review.

## Evidence Requirements

Show the manifest reference, resolved artifact, provenance or signature state and the trust
boundary crossed. A reviewed mutable tag remains a lead, not a closed issue.

## False Positive

A typosquat that is not actually resolved; a private scope correctly configured; a build
artifact that is verified by signature at deploy time.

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

## References

MITRE CWE, NIST SSDF, GitHub Security Advisories.

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Dependency confusion | Internal package name in public registry | Integrity: build resolves attacker-controlled package | Check published names from public metadata only | Scope locked to private registry |
| Unpinned CI action | Action reference by mutable tag | Integrity: workflow can change without review | Read pinned workflow in authorized repository | SHA-pinned; a reviewed mutable tag is still a lead |
| Build artifact leakage | Source map, `.env`, `.git`, CI log | Tenant: secret or internal route disclosed | Read only within authorized scope | Artifact contains no live secret |
| Typosquat dependency | Similar package name in manifest | Integrity: wrong package installed | Compare name with official documentation | Package verified and benign |

Never publish a package or claim a namespace to test this class. Supply-chain actions can
affect unrelated systems; any active test needs explicit written authorization.
