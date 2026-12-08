---
id: zs.ref.vuln.cloud
name: cloud-infrastructure-playbook
version: 0.1.0
canonical_source: true
domain: network
---

# Cloud and Infrastructure Playbook

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Public storage bucket | Public read or write policy | Tenant: anonymous access to organization data | Read-only public metadata from owner-supplied records | Policy intentionally public and contains no sensitive data |
| IMDS reachable via fetch feature | URL parameter naming an internal address | Integrity: server fetches internal metadata | Use owned callback only; no metadata credential use | A callback proves egress, not internal metadata access; require response content and an allowlist check |
| Exposed orchestration API | Unauthenticated Kubernetes or Docker endpoint | Authentication: anonymous read or exec | Observe anonymous read-only response | Authentication enforced |
| IAM trust confusion | Role assumption with external principal | Authorization: unrelated principal assumes role | Review policy text from authorized source | Trust policy restricted |

Never use discovered credentials or access metadata belonging to another tenant. Cloud
findings require explicit written scope for the exact account and service.
