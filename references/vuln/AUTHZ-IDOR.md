---
id: zs.ref.vuln.authz-idor
name: authorization-idor-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# Authorization and IDOR Playbook

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Object-level IDOR | Object ID in path, query or body | Authorization: user A reads/writes user B object | Compare owned test accounts A and B on the same object ID | Both accounts only see their own objects |
| Function-level bypass | Admin or internal route | Authorization: low-privilege role reaches privileged action | Request route as owned low-privilege account | Denied consistently |
| Tenant isolation gap | Tenant ID or organization header | Tenant: cross-organization data returned | Use two owned test tenants | Server scopes query to authenticated tenant |
| Mass assignment | Extra fields accepted on profile or order | Integrity: client sets privileged field | Submit inert extra field on owned account | Server ignores or rejects unknown fields |

Record both sides of every comparison. Write impact requires PoC tier 2 with an
`isolation_ref` per `zs.rules.poc-discipline`.
