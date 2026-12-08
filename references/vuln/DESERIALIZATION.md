---
id: zs.ref.vuln.deserialization
name: deserialization-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# Deserialization Playbook

Rows are hypotheses, not findings.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Unsafe object load | `pickle`, `yaml.load`, `unserialize`, `BinaryFormatter` in pinned source | Integrity: attacker-controlled structure reaches loader | Trace entry point and call path with inert marker | Safe loader or signed input only |
| Signed cookie structure | Serialized session payload | Authentication: payload tampering accepted | Decode owned cookie locally; observe rejection on inert change | Type-restricted loader; a signature alone does not remove deserialization risk |
| XML external entity | XML upload or SOAP endpoint | Tenant: external file or URL resolved | Use owned callback with inert content | External entities disabled |

Do not execute commands or read real files to prove impact. Command-execution proof belongs
to P06 tier 3 with separate written sign-off and an isolated target.
