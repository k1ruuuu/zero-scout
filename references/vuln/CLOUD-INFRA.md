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

### Advanced mechanism and trust model

The resource hierarchy determines the scope of a cloud policy, but effective access also depends on identity, inheritance, conditions, service-specific data permissions and explicit restrictions. Distinguish cloud management plane, data plane, workload identity and network isolation. A provider's shared responsibility model defines control ownership; it is not proof that a customer configuration is secure.

## Classification

CL-CLOUD in `zs.ref.taxonomy.registry` (CWE-732/CWE-668); keep advisory findings under
CL-NDAY with a concrete class.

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

### Advanced control assurance

| Control area | Design invariant and rationale | Defensive verification evidence |
|---|---|---|
| AWS effective access | Identity and resource policies, organizational restrictions and role boundaries can combine. Use narrowly scoped roles, approved storage visibility and auditable access. | Review owner-provided effective-policy reports, account/resource identifiers and synthetic access-policy decisions. |
| Azure effective access | Microsoft Entra identity and Azure RBAC scopes differ from service-level data permissions; managed identities reduce exported credential risk. | Review resource hierarchy, policy assignments, data-plane access rules and owner-approved role evaluation records. |
| Google Cloud effective access | Organization, folder, project and resource policies have inheritance; service-account administration is distinct from resource access. | Review owner-generated IAM reports, scoped workload identity and approved resource-policy outcomes. |
| Kubernetes workload and control plane | Namespaces, RBAC, admission, pod security and network policy protect different properties; policy declaration is not enforcement evidence. | Review effective owner-supplied manifests, admission records and synthetic configuration checks; avoid accessing live workloads. |
| Secrets and metadata | Workload credential issuance, storage and lifetime must be scoped to the workload. Metadata reachability and credential exposure are separate facts. | Review owner-provided architecture and configuration evidence; no metadata credentials or live internal resource access. |
| Data classification and exposure | Public resources may be intentional; write privileges, sensitive content and policy drift require separate evaluation. | Review approved classification and effective resource policy, not object names or external callbacks. |
| Audit and remediation lifecycle | Maintain control-plane logs, identity inventory and reversible policy changes. Account-specific exceptions must be owner-approved. | Review redacted audit metadata and synthetic policy regression; verify change owner and corrected deployment. |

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

### Worked assurance case

An owner-approved AWS bucket publishes a public brochure, while writes remain restricted to a deployment identity. The supplied evidence establishes intended public readability, not unauthorized disclosure. An Azure role assignment whose data-plane permissions have not been evaluated remains an open review question. Neither case warrants extrapolating permissions across accounts or tenants.

**Decision rule:** distinguish a documented control defect, expected behavior, insufficient evidence and a confirmed defect in a synthetic fixture. Never infer production impact from the fixture alone.

## Remediation

Restrict policy, isolate the network, rotate exposed workload identity and enable audit logging.

## Regression Testing

Re-test the anonymous request and confirm the policy change is effective at the resource scope.

### Acceptance and regression contract

Preserve positive and negative local controls; record version, policy identifier, fixture provenance, expected result, actual result and remaining coverage gaps. A passing test covers only its stated invariant. P04 remains read-only; changes to real deployments require separate owner authorization and rollback.

## References

[NIST SSDF 1.1](https://csrc.nist.gov/pubs/sp/800/218/final) for lifecycle context. Use the provider-specific official documentation linked in the AWS, Azure, Google Cloud and Kubernetes sections above, with the exact evaluated service and policy version.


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
