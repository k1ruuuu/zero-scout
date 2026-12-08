---
id: zs.ref.vuln.cloud
name: cloud-infrastructure-playbook
version: 0.1.0
canonical_source: true
domain: network
---

# Cloud and Infrastructure Playbook

## Overview

Cloud findings depend on provider identity models, resource hierarchy and shared
responsibility. AWS, Azure, GCP and Kubernetes are not interchangeable.

## Security Model

Map principals (users, roles, workloads, service accounts), resources and the policy plane
that connects them. A callback proves egress, not internal metadata access.

## Technical Background

IAM policies, workload identity, secret stores, network isolation and logging differ by
provider. Container namespaces and orchestration RBAC add another layer above the host.

## Classification

CL-CLOUD in `zs.ref.taxonomy.registry` (CWE-732/CWE-668); keep advisory findings under
CL-NDAY with a concrete class.

## Root Cause

Overly broad resource policy, public storage, unauthenticated orchestration API, leaked
workload identity, or missing network isolation.

## Preconditions

Written scope for the exact account or cluster, owner-supplied configuration, and read-only
observation. Do not use discovered credentials.

## Security Controls

Least-privilege IAM, private resources, workload identity binding, secret management, network
isolation, audit logging and resource ownership tags.

## Evidence Requirements

Show the anonymous or unauthorized principal, the resource reached, and the content proving
sensitive data or metadata. A callback alone is insufficient.

## False Positive

A bucket intentionally public with no sensitive data; a metadata endpoint blocked by policy;
a managed service that proxies the request without exposing internal data.

## False Negative

Redirects and service chaining can hide internal access; policies can be evaluated at a
different scope than the resource.

## Impact Analysis

State which account, resource and data or capability were exposed, including cross-account scope.

## Lab Case Studies

- Owner-supplied policy grants anonymous read to a test bucket: tenant boundary crossed.
- Fetch feature returns metadata content from an isolated lab endpoint: internal access proven.
- Orchestration API allows anonymous read of workload config: management boundary crossed.

## Remediation

Restrict policy, isolate the network, rotate exposed workload identity and enable audit logging.

## Regression Testing

Re-test the anonymous request and confirm the policy change is effective at the resource scope.

## References

MITRE CWE, NIST SSDF, OWASP ASVS; `references/platforms/cloud/` and `containers/`.

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Public storage bucket | Public read or write policy | Tenant: anonymous access to organization data | Read-only public metadata from owner-supplied records | Policy intentionally public and contains no sensitive data |
| IMDS reachable via fetch feature | URL parameter naming an internal address | Integrity: server fetches internal metadata | Use owned callback only; no metadata credential use | A callback proves egress, not internal metadata access; require response content and an allowlist check |
| Exposed orchestration API | Unauthenticated Kubernetes or Docker endpoint | Authentication: anonymous read or exec | Observe anonymous read-only response | Authentication enforced |
| IAM trust confusion | Role assumption with external principal | Authorization: unrelated principal assumes role | Review policy text from authorized source | Trust policy restricted |

Never use discovered credentials or access metadata belonging to another tenant. Cloud
findings require explicit written scope for the exact account and service.
