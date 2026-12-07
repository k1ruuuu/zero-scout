---
id: zs.ref.vuln.network
name: network-playbook
version: 0.1.0
canonical_source: true
domain: network
---

# Network / Internet Playbook

Read-only orientation and boundary hypotheses for exposed services. Version banners alone
are never findings. Each row is a hypothesis, not a finding.

| Class | Signal from surface | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Exposed management interface | Admin panel, console, or dashboard on a public host | Authentication: management plane reachable without intended controls | Observe login page, published docs, and access restrictions | Interface is intentionally public with accepted authentication |
| Default configuration | Factory banner or unconfigured service response | Authentication: shipped credentials or open policy still active | Compare against vendor documentation only; do not guess credentials | Owner confirms configuration changed; no undocumented access |
| Version / component exposure | Banner, header, or error naming a version | Integrity: a specific known flaw is reachable and exploitable | Fingerprint from public data; check advisory applicability | Version alone with no demonstrated affected behavior |
| Unauthenticated protocol | Public SNMP, LDAP, Redis, Memcached, Docker, or K8s API response | Tenant/integrity: anonymous read or write on internal data | Observe whether anonymous queries return data; no writes | Authentication required; data is intentionally public |
| Mail relay abuse | Open relay signal from published configuration | Integrity: third-party message sending without authorization | Review DNS and published policy; do not send mail | Relay restricted to authorized domains |
| TLS / certificate misconfiguration | Certificate chain, hostname mismatch, weak protocol | Authentication: identity cannot be verified | Inspect certificate metadata from public observation | Certificate valid and hostname matches |
| DNS / zone exposure | Zone transfer or public record listing internal names | Tenant: internal topology disclosed to anonymous party | Observe whether a public transfer is accepted | Transfer denied; records are intentionally public |
| VPN / gateway appliance | Remote-access login page or version endpoint | Authentication: pre-auth flaw on a public gateway | Fingerprint version from public response; match to advisory | No reachable affected endpoint; version inconclusive |
| NTLM / negotiate disclosure | `WWW-Authenticate: NTLM` or `Negotiate` anonymously | Tenant: internal domain and host names leaked | Capture the anonymous challenge headers | Challenge omitted; information already public |
| Redirect / proxy misconfiguration | Proxy headers or path-based routing observed | Authorization: internal route reachable from public entry | Observe routing difference with benign paths | Internal routes blocked; headers ignored |

Any active verification requires `zs.rules.active-safety` and explicit authorization for
the exact host and technique. Do not perform port sweeps, credential attempts, or load
tests from this playbook.
