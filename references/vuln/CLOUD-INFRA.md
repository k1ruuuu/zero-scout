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

### AWS

Review organization and account boundaries, IAM principal and resource policies, permissions boundaries and service control policies. Evaluate effective permissions rather than a single policy fragment. Prefer short-lived role credentials and explicitly owned resources. For S3, combine appropriate account/bucket Block Public Access settings with explicit resource access policy and data classification. Keep CloudTrail records and configuration snapshots available to the owner. See [Amazon S3 security best practices](https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html).

### Azure

Separate Microsoft Entra tenant identities from Azure subscription, resource group and resource scopes. Azure RBAC assignment and service-specific data-plane permission may differ. Prefer managed identities, narrow role assignments, appropriately private storage and Key Vault access, and review effective policy and logs with the owner. See [Azure identity and access management best practices](https://learn.microsoft.com/en-us/azure/security/fundamentals/identity-management-best-practices).

### Google Cloud

Organization, folder, project and resource levels determine policy inheritance. Separate service-account identity from the workload using it and from people authorized to administer it. Prefer workload identity and short-lived credentials over exported keys, narrow roles and appropriate storage access controls. See [Google Cloud service account best practices](https://docs.cloud.google.com/iam/docs/best-practices-service-accounts).

### Kubernetes

A namespace is not a complete security boundary. Use least-privilege RBAC, an appropriate Pod Security Standard, network policies supported by the network implementation, scoped workload identities and protected secret storage. Distinguish control-plane access from container runtime isolation. Review owner-supplied manifests and policy evaluation; do not assume a declared NetworkPolicy is enforced. See [Kubernetes security checklist](https://kubernetes.io/docs/concepts/security/security-checklist/).

All providers: record resource identifiers and policy provenance without exposing credentials or personal data. Configuration evidence alone supports a control assessment, not automatic proof of exploitability.

### Effective permissions and shared responsibility

Cloud access is evaluated within provider-specific hierarchies and policy models. An identity may have permission to administer a resource without being entitled to read its data, or vice versa. Establish the exact account or project, resource, principal, inherited policy, conditions, effective access and owner-approved purpose. Do not combine policies from different tenants or deployment versions. The provider's responsibility varies by service model; the customer must verify its own assigned controls.

AWS policy assessment should consider applicable identity and resource policies, organization controls, permissions boundaries and the service's evaluation semantics. Azure separates tenant identity, management-plane RBAC and service data-plane controls; inheritance and conditions need service-specific context. Google Cloud IAM inheritance and resource hierarchy should be considered alongside service account and workload identity policy. Kubernetes authorization, admission, workload execution and network policy are distinct layers; an object admitted to a cluster is not necessarily authorized to perform every runtime operation.

Secrets should be managed with scoped identity, restricted access and rotation. Logging requires suitable retention and protection, not merely enabling a service. Public network access and public data access are different; an explicitly published object may be legitimate. Review effective controls and data classification without obtaining credential material.

## Classification

CL-CLOUD in `zs.ref.taxonomy.registry` (CWE-732/CWE-668); record CL-NDAY only as advisory metadata, never as a candidate class.

## Root Cause

Overly broad resource policy, public storage, unauthenticated orchestration API, leaked
workload identity, or missing network isolation.

## Preconditions

Written scope for the exact account or cluster, owner-supplied configuration, and read-only
observation. Do not use discovered credentials.

**Phase boundary:** P04 is read-only and limited to authorized source/configuration review or already supplied redacted observations. State-changing checks, if required, are P06 only, with explicit written authorization, isolation, owner review and cleanup obligations. No live exploitation, credential reuse, real user data or destructive activity is authorized by this playbook.

## Security Controls

Least-privilege IAM, private resources, workload identity binding, secret management, network
isolation, audit logging and resource ownership tags.

### Provider-specific assurance matrix

| Provider | Policy context | Owner-provided evidence | Local regression focus |
|---|---|---|---|
| AWS | Account, role and resource policy | Approved identity/resource policy and effective access report | Synthetic principal/resource decisions |
| Azure | Entra tenant, subscription and data-plane authority | Role assignment and service policy export | Scope and role separation |
| GCP | Organization, folder, project and workload identity | IAM inheritance and approved service account policy | Synthetic resource access decisions |
| Kubernetes | Cluster, namespace, service account and admission | Effective RBAC, admission and network policy snapshots | Approved workload and denied policy fixtures |
| Containers | Image provenance and runtime containment | Digest, deployment security settings and owner justification | Local deployment-policy assertions |

Owner-supplied policy simulations are useful evidence of expected decisions but may omit dynamic conditions or a service-specific authorization layer. Record what the evaluation covers. A declared Kubernetes NetworkPolicy is not proof that a compatible network implementation enforces it.

## Evidence Requirements

Show the anonymous or unauthorized principal, the resource reached, and the content proving
sensitive data or metadata. A callback alone is insufficient.

### Control-assurance interpretation

Policy simulation and effective deployment decisions are different evidence classes. A public read grant for an approved document says nothing about write rights or other resources. Review owner-provided resource policy and approved data classification without accessing external tenants or credentials. See zs.ref.controls.platform and `zs.ref.controls.evidence`. These references do not authorize overcoming protections. In legacy lookup tables, a kill criterion is only valid with independent evidence of the assessed hypothesis; a blocked or identical response alone is inconclusive.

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

### Remediation and applicability

An invented storage account contains a public brochure and a private synthetic report. Public read is approved for the brochure only. A policy statement alone may be insufficient to show the effective access of either object; compare the intended data classification and supplied effective access decisions. Correct at the appropriate resource/identity boundary, verify legitimate access is preserved, and monitor owner-approved policy drift. Do not inspect metadata credentials, other tenants' resources or real sensitive records to establish a claim.

Provider references are already linked in this playbook; use the exact service and policy version applicable to the deployment. See [Kubernetes security checklist](https://kubernetes.io/docs/concepts/security/security-checklist/) for cluster control coverage.

## References

MITRE CWE, NIST SSDF, OWASP ASVS; `references/platforms/cloud/` and `containers/`.

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Public storage bucket | Public read or write policy | Tenant: anonymous access to organization data | Read-only public metadata from owner-supplied records | Read and write permissions separately match the owner-approved data classification and access policy |
| IMDS reachable via fetch feature | URL parameter naming an internal address | Integrity: server fetches internal metadata | Use owned callback only; no metadata credential use | A callback proves egress, not internal metadata access; require response content and an allowlist check |
| Exposed orchestration API | Unauthenticated Kubernetes or Docker endpoint | Authentication: anonymous read or exec | Observe anonymous read-only response | Authentication enforced |
| IAM trust confusion | Role assumption with external principal | Authorization: unrelated principal assumes role | Review policy text from authorized source | Trust policy restricted |

Never use discovered credentials or access metadata belonging to another tenant. Cloud
findings require explicit written scope for the exact account and service.
