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

### Advanced mechanism and trust model

Separate physical and logical reachability, service identity, channel security, authentication and authorization. The intended management plane may be reachable through an approved access service while the data plane has a different policy. Record network zones and owners, ingress and egress policy, service identity, protocol version and configuration provenance. Reachability does not demonstrate permission to perform an operation.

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

### Advanced control assurance

| Control area | Design invariant and rationale | Defensive verification evidence |
|---|---|---|
| Network segmentation | Document permitted paths by source zone, destination and purpose; network location alone does not establish identity. | Review owner-supplied effective routing and firewall policy snapshots plus local integration assertions. |
| Management plane | Limit administrative services to approved identities and management access paths; maintain auditability. | Review management access policy, approved exposure and synthetic allow/deny policy results. |
| Protocol authentication | Service identity, authentication and data permissions vary by protocol; public directory information may be intentional. | Review service configuration and owner-defined data classifications, not service banners alone. |
| TLS and certificates | Check intended endpoint identity, trusted chain, validity period and protocol policy separately. | Use owner-provided certificate metadata and local certificate-validation results; absence of one optional hardening feature does not prove compromise. |
| DNS and email | DNS publication and mail-routing authorization serve different functions. Define expected public records and relay policy. | Review approved configuration and synthetic policy evaluation; do not transmit messages or perform active discovery. |
| Service version and lifecycle | A banner may differ from the deployed package due to vendor builds, proxies and backports. | Review package provenance, owner inventory and advisory applicability before drawing conclusions. |

## Evidence Requirements

Separate (1) publicly visible service metadata from (2) unsafe configuration from (3) an
observed anonymous read of protected data. Only level 3 supports a boundary claim.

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

### Worked assurance case

An owner-provided network diagram shows a public management login behind a documented authentication service. The supplied policy denies anonymous administrative actions, so visibility of the login page is not itself a control violation. If no effective access-policy evidence is available, do not claim the management plane is protected or exposed beyond its known reachability.

**Decision rule:** distinguish a documented control defect, expected behavior, insufficient evidence and a confirmed defect in a synthetic fixture. Never infer production impact from the fixture alone.

## Remediation

Restrict binding and segmentation, require authentication on management endpoints, remove
legacy protocol defaults, and validate proxy forwarding rules.

## Regression Testing

Re-test the exact anonymous request after the fix and confirm that public metadata no
longer includes internal topology.

### Acceptance and regression contract

Preserve positive and negative local controls; record version, policy identifier, fixture provenance, expected result, actual result and remaining coverage gaps. A passing test covers only its stated invariant. P04 remains read-only; changes to real deployments require separate owner authorization and rollback.

## References

[RFC 9112](https://www.rfc-editor.org/rfc/rfc9112.html) for HTTP/1.1 semantics when relevant; [NIST SSDF 1.1](https://csrc.nist.gov/pubs/sp/800/218/final) for software lifecycle practices. These do not replace protocol- and deployment-specific security requirements.


MITRE CWE, OWASP ASVS, NIST SSDF. Advisory applicability follows `zs.ref.research.advisory`.

Read-only orientation and boundary hypotheses for exposed services. Version banners alone
are never findings. Each row is a hypothesis, not a finding.

| Class | Signal from surface | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Exposed management interface | Admin panel, console, or dashboard on a public host | Authentication: management plane reachable without intended controls | Observe login page, published docs, and access restrictions | Interface is intentionally public with accepted authentication |
| Default configuration | Factory banner or unconfigured service response | Authentication: shipped credentials or open policy still active | Compare against vendor documentation only; do not guess credentials | Owner confirms configuration changed; no undocumented access |
| Version / component exposure | Banner, header, or error naming a version | Integrity: a specific known flaw is reachable and exploitable | Fingerprint from public data; check advisory applicability | Version alone with no demonstrated affected behavior |
| Unauthenticated protocol | Public SNMP, LDAP, Redis, Memcached, Docker, or K8s API response | Tenant/integrity: anonymous read or write on internal data | Observe whether anonymous queries return data; no writes | Authentication required; data is intentionally public |
| Mail relay abuse | Open relay signal from published configuration | Integrity: third-party message sending without authorization | Review DNS and published policy; do not send mail | Relay restricted to authorized domains |
| TLS / certificate misconfiguration | Certificate chain, hostname mismatch, weak protocol | Authentication: identity cannot be verified | Inspect certificate metadata from public observation | Certificate, trust chain, identity and configured protocol policy verified |
| DNS / zone exposure | Zone transfer or public record listing internal names | Tenant: internal topology disclosed to anonymous party | Observe whether a public transfer is accepted | Transfer denied; records are intentionally public |
| VPN / gateway appliance | Remote-access login page or version endpoint | Authentication: pre-auth flaw on a public gateway | Fingerprint version from public response; match to advisory | No reachable affected endpoint; version inconclusive |
| NTLM / negotiate disclosure | `WWW-Authenticate: NTLM` or `Negotiate` anonymously | Tenant: internal domain and host names leaked | Capture the anonymous challenge headers | Challenge omitted; information already public |
| Redirect / proxy misconfiguration | Proxy headers or path-based routing observed | Authorization: internal route reachable from public entry | Observe routing difference with benign paths | Internal routes blocked; headers ignored |

Any active verification requires `zs.rules.active-safety` and explicit authorization for
the exact host and technique. Do not perform port sweeps, credential attempts, or load
tests from this playbook.
