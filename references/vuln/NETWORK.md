---
id: zs.ref.vuln.network
name: network-playbook
version: 0.1.0
canonical_source: true
domain: network
---

# Network / Internet Playbook

## Overview

Network findings come from exposed services, unsafe protocol configuration, and misplaced
trust between network zones. A banner alone is not a finding.

## Security Model

Management plane and data plane have different trust requirements. Public listeners,
internal segments, and administrative networks are separated by controls that should
prevent an external actor from reaching management functions.

## Technical Background

Service discovery, TLS negotiation, DNS delegation, mail relay behavior and proxy routing
each expose different observations. Public information, unsafe configuration, a crossed
boundary, and demonstrable risk are four distinct levels; do not collapse them.

### Segmentation and service trust

Define management, application, storage and monitoring planes with explicit owners and expected reachability. A publicly reachable endpoint may be intentional; the control question is whether an unauthorized principal can access a protected capability or data. Prefer owner-provided diagrams, firewall and access policy snapshots, service configuration and certificate metadata. Keep visibility separate from authorization.

TLS identity verification requires a trusted chain, correct identity, valid time and appropriate protocol/cipher policy. A valid certificate alone does not establish that every protocol setting meets the policy. DNS visibility and mail routing are intentional in many deployments; classify disclosures against information sensitivity and intended audience. Internal network location should not be the sole authentication control.

Regression checks can use offline policy evaluation and isolated integration fixtures to confirm intended access and denied access. Document network policy scope, effective service identity and deployment version. Do not infer a vulnerability from a banner or a missing response, and avoid active tests that disrupt services.

### Network architecture and effective trust

Document the owner-defined connectivity model as a relationship between source identity or network, destination service, protocol, purpose and expected control. A perimeter firewall, security group, host firewall, reverse proxy and application authentication each enforce different properties. A network rule allowing access to a service does not grant authorization within that service. Segmentation can reduce blast radius but does not turn every internal principal into a trusted administrator.

Distinguish a control-plane endpoint used to configure infrastructure from a data-plane endpoint serving application traffic. Management traffic should have a narrowly approved access model, appropriate strong identity verification and audit logging. Network address translation and load balancing can obscure the actual destination; use owner-provided topology and policy records rather than treating hostnames or banners as proof of resource ownership.

TLS authenticates a service under a specified trust policy and protects transport data. Certificate validity, service identity, trust-anchor selection and supported protocol policy are separate questions. A plaintext protocol may be intentionally confined to an isolated environment, but that design requires a documented threat model. DNS public records and internal names should be classified by sensitivity and intended audience.

## Classification

Use `zs.ref.taxonomy.registry`: exposed service, default configuration, TLS/DNS weakness,
or cloud misconfiguration (CL-CLOUD) with the appropriate CWE hint.

## Root Cause

Services bound to the wrong interface, missing authentication on management endpoints,
legacy protocol defaults, or implicit trust between zones.

## Preconditions

Written scope covering the exact host and technique, P03 asset inventory, and read-only
observation first. Active probes follow `zs.rules.active-safety`.

**Phase boundary:** P04 is read-only and limited to authorized source/configuration review or already supplied redacted observations. State-changing checks, if required, are P06 only, with explicit written authorization, isolation, owner review and cleanup obligations. No live exploitation, credential reuse, real user data or destructive activity is authorized by this playbook.

## Security Controls

Network segmentation, authenticated management plane, TLS with valid hostname, restricted
relay, DNS transfer controls, and centralized logging of administrative access.

### Control and evidence matrix

| Area | Expected design | Evidence from owner | Local verification |
|---|---|---|---|
| Management plane | Explicit administrative identity and restricted reachability | Access policy and topology | Allowed/denied synthetic policy decisions |
| Segmentation | Documented zone and workload access | Effective ingress/egress rules | Policy evaluation over invented identities |
| TLS | Appropriate trust and service identity | Certificate policy and listener configuration | Library trust tests with synthetic certificates |
| DNS | Intentional public/private visibility | Zone ownership and publication policy | Expected record classification |
| Mail routing | Documented relay and identity policy | Approved mail configuration | Local policy unit tests, no mail sent |
| Service configuration | Supported and owner-approved access policy | Configuration and deployment version | Expected anonymous/authenticated outcomes |

Review evidence at the actual enforcement layer. A diagram may be stale; a configuration excerpt may not be effective; a public banner may be produced by an intermediary. A missing response does not establish a deny rule.

## Evidence Requirements

Separate (1) publicly visible service metadata from (2) unsafe configuration from (3) an
observed anonymous read of protected data. A boundary claim requires evidence appropriate to the claimed control: protected data exposure is one example, while independently established integrity, authentication or configuration violations require their own evidence.

### Control-assurance interpretation

A network ACL decision proves a bounded connectivity outcome, not identity or application authorization. Match owner-approved topology to effective policy and preserve uncertainty about unresolved deployment configuration. Do not seek alternate paths around a restriction. See zs.ref.controls.platform and `zs.ref.controls.evidence`. These references do not authorize overcoming protections. In legacy lookup tables, a kill criterion is only valid with independent evidence of the assessed hypothesis; a blocked or identical response alone is inconclusive.

## False Positive

Version exposure without a reachable affected path, an intentionally public service, or a
default banner already changed by the owner.

## False Negative

Management interfaces behind a proxy can hide on the public address; a relay may be closed
only to external senders; TLS mismatch may be resolved at a load balancer.

## Impact Analysis

Show that an unauthenticated or low-privilege actor reached a management function, internal
data, or a trust relationship the design says should be inaccessible.

## Lab Case Studies

- Public admin panel with anonymous read of configuration: boundary crossed at management plane.
- Open relay observed only from an owned sender: configuration risk, not yet external abuse.
- NTLM challenge leaking an internal domain name: information disclosure with limited impact.

## Remediation

Restrict binding and segmentation, require authentication on management endpoints, remove
legacy protocol defaults, and validate proxy forwarding rules.

## Regression Testing

Re-test the exact anonymous request after the fix and confirm that public metadata no
longer includes internal topology.

### Remediation and decision

In a fictitious deployment, the owner intentionally exposes a public status page while its administration interface is restricted. A public record for the status service is expected, not a vulnerability. A local configuration test may demonstrate a divergence from the documented administration policy, but real deployment applicability requires effective configuration evidence. Preserve intended client connectivity when tightening policy and test rollback with the owner. Do not infer availability impact from an unsupported configuration claim.

Reference: [RFC 9325](https://datatracker.ietf.org/doc/html/rfc9325) for TLS/DTLS guidance (consult current errata and updates), and the relevant vendor documentation for the installed product and version.

## References

MITRE CWE, OWASP ASVS, NIST SSDF. Advisory applicability follows `zs.ref.research.advisory`.

Read-only orientation and boundary hypotheses for exposed services. Version banners alone
are never findings. Each row is a hypothesis, not a finding.

| Class | Signal from surface | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Exposed management interface | Admin panel, console, or dashboard on a public host | Authentication: management plane reachable without intended controls | Observe login page, published docs, and access restrictions | Interface is intentionally public with accepted authentication |
| Default configuration | Factory banner or unconfigured service response | Authentication: shipped credentials or open policy still active | Compare against vendor documentation only; do not guess credentials | Owner confirms configuration changed; no undocumented access |
| Version / component exposure | Banner, header, or error naming a version | Integrity: a specific known flaw is reachable and exploitable | Fingerprint from public data; check advisory applicability | Version alone is insufficient; independent non-applicability evidence is required to dismiss the specific hypothesis |
| Unauthenticated protocol | Public SNMP, LDAP, Redis, Memcached, Docker, or K8s API response | Tenant/integrity: anonymous read or write on internal data | Observe whether anonymous queries return data; no writes | Authentication required; data is intentionally public |
| Mail relay abuse | Open relay signal from published configuration | Integrity: third-party message sending without authorization | Review DNS and published policy; do not send mail | Relay restricted to authorized domains |
| TLS / certificate misconfiguration | Certificate chain, hostname mismatch, weak protocol | Authentication: identity cannot be verified | Inspect certificate metadata from public observation | Certificate, trust chain, identity and configured protocol policy verified |
| DNS / zone exposure | Zone transfer or public record listing internal names | Tenant: internal topology disclosed to anonymous party | Observe whether a public transfer is accepted | Transfer denied; records are intentionally public |
| VPN / gateway appliance | Remote-access login page or version endpoint | Authentication: pre-auth flaw on a public gateway | Fingerprint version from public response; match to advisory | Verified non-applicability in the assessed deployment; unknown reachability or version stays inconclusive |
| NTLM / negotiate disclosure | `WWW-Authenticate: NTLM` or `Negotiate` anonymously | Tenant: internal domain and host names leaked | Capture the anonymous challenge headers | Challenge omitted; information already public |
| Redirect / proxy misconfiguration | Proxy headers or path-based routing observed | Authorization: internal route reachable from public entry | Observe routing difference with benign paths | Internal routes blocked; headers ignored |

Any active verification requires `zs.rules.active-safety` and explicit authorization for
the exact host and technique. Do not perform port sweeps, credential attempts, or load
tests from this playbook.
