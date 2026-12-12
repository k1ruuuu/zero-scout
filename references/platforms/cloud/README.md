---
id: zs.ref.platform.cloud
name: cloud-context
version: 0.1.0
canonical_source: true
---

# Cloud Context

Load with `zs.ref.vuln.cloud`.

- Provider identity model, resource hierarchy and shared responsibility.
- Workload identity, secret management and network isolation.
- Metadata access must be proven by response content, not callback alone.

## Shared responsibility and effective access

A provider secures infrastructure according to its service model; the customer remains responsible for the controls assigned to its account and workload. Determine organization and resource ownership, data classification, approved exposure and effective permissions using owner-provided records. Policy inheritance, explicit deny, condition evaluation and separate data-plane permissions vary between services.

| Provider | Identity/resource boundary | Recommended controls |
|---|---|---|
| AWS | Organization, account, IAM role, resource | Short-lived role credentials, least privilege, S3 access policy, audit records |
| Azure | Entra tenant, subscription, resource group, resource | Managed identity, scoped RBAC, service data-plane policy, logging |
| Google Cloud | Organization, folder, project, resource | Narrow IAM roles, workload identity, minimized service-account keys |
| Kubernetes | Cluster, namespace, workload, service account | Scoped RBAC, admission policy, pod security, network isolation |

## Evidence and regression

Preserve policy version, account/resource reference, owner intent and effective access decisions. An exported policy fragment or a callback is not proof of unauthorized data access. Review synthetic policy fixtures and owner-generated authorization reports; do not use discovered credentials or query third-party accounts. Changes require owner approval and documented rollback.

## References

- [AWS S3 security practices](https://docs.aws.amazon.com/AmazonS3/latest/userguide/security-best-practices.html)
- [Azure identity best practices](https://learn.microsoft.com/en-us/azure/security/fundamentals/identity-management-best-practices)
- [Google Cloud service accounts](https://docs.cloud.google.com/iam/docs/best-practices-service-accounts)
- [Kubernetes security checklist](https://kubernetes.io/docs/concepts/security/security-checklist/)
