---
id: zs.ref.vuln.iot
name: iot-playbook
version: 0.1.0
canonical_source: true
domain: iot
---

# IoT Playbook

## Overview

IoT reviews span digital interfaces, device identity, update systems and physical actuators.
Information security and physical safety require separate treatment.

## Security Model

Device, cloud service, mobile companion and operator are distinct principals. Firmware,
configuration and actuator commands cross trust boundaries that depend on signatures and
provisioning identity.

## Technical Background

Local web interfaces, MQTT/CoAP, OTA pipelines, debug ports and device-to-cloud credentials
each have different trust assumptions. Secure boot and hardware roots of trust determine
whether firmware integrity claims are meaningful.

### Device lifecycle and safety

Separate device, physical interface, local network, update service and cloud account boundaries. Secure provisioning binds unique device identity to the intended owner and supports revocation and safe re-enrollment. A firmware signature protects authenticity only when verified with a trusted key before use; secure boot and rollback protection protect different lifecycle stages. Update failure behavior and recovery must preserve safety and availability.

Design debug interfaces for the production threat model, use least-privilege broker/topic policies and protect sensitive local configuration. Network isolation is defense in depth, not a replacement for authentication when physical or network adversaries are in scope. Review data sensitivity, consent, retention and device-to-cloud authorization separately.

Use owner-supplied firmware metadata and synthetic device configurations in an isolated environment. Check expected version and signature policy, safe update rejection, owner transfer and credential lifecycle without operating real actuators or changing production firmware. Physical safety hazards require specialist review and stop conditions.

### Advanced mechanism and trust model

Map device ownership from manufacture and provisioning through operation, updates, ownership transfer and retirement. Local interfaces, sensors, actuators, firmware, companion applications and cloud services represent different trust boundaries. The safety case is independent of confidentiality: an action can be unsafe even if no information is disclosed. Operational safety constraints take precedence over security review objectives.

## Classification

Use `zs.ref.taxonomy.registry` with CL-CLOUD for cloud linkage and CL-NDAY for known firmware
advisories; keep physical-safety observations in a separate finding.

## Root Cause

Unauthenticated local interfaces, unsigned or rollback-able updates, shared device identity,
and debug interfaces enabled in production builds.

## Preconditions

Owned device or lab instance, written scope covering physical testing, and an isolated
network. Do not disrupt production devices.

**Phase boundary:** P04 is read-only and limited to authorized source/configuration review or already supplied redacted observations. State-changing checks, if required, are P06 only, with explicit written authorization, isolation, owner review and cleanup obligations. No live exploitation, credential reuse, real user data or destructive activity is authorized by this playbook.

## Security Controls

Signature verification, secure boot, rollback protection, unique per-device credentials,
provisioning revocation, network isolation and safety interlocks.

### Advanced control assurance

| Control area | Design invariant and rationale | Defensive verification evidence |
|---|---|---|
| Device identity and provisioning | Bind device identity to the intended owner; use scoped credentials and documented revocation, transfer and re-enrollment policy. | Review owner-supplied lifecycle records and synthetic identity-state tests. |
| Firmware trust | Authenticate approved firmware before use; secure boot, update signature verification and rollback protection address distinct phases. | Review owner-supplied signature policy and local update-verifier unit tests, without modifying devices. |
| Local management and broker access | Management interface and messaging permissions should enforce intended identities, topics and operations. | Review owner-provided access-policy records and local synthetic configuration tests. |
| Physical and debug controls | Production debug capabilities should match the physical threat model and safety requirements. | Review authorized design documentation and release configuration; do not operate actuators or alter device state. |
| Sensitive data and transport | Minimize stored credentials and telemetry, protect transport identity, and define data retention. | Review classification, redacted configuration and local mocked trust tests. |
| Recovery and fail-safe behavior | Power or update failure should preserve documented safe state and enable owner-controlled recovery. | Review specialist-approved synthetic failure-mode tests and hazard analysis; no real equipment changes. |

## Evidence Requirements

Show device identity, the update or command path, and the resulting state change on the
owned device. A physical safety claim needs a safety-specific observation.

## False Positive

A documented local-only service, a default credential already changed on the unit, or an
unsigned artifact that never reaches the update path.

## False Negative

Update checks may run only at boot; debug ports may be physically disabled but logically enabled.

## Impact Analysis

Separate confidentiality/integrity consequences from physical safety consequences. Quantify
which devices share an identity or firmware image.

## Lab Case Studies

- Local interface accepting commands without auth on a lab device: management boundary crossed.
- Update endpoint accepting an unsigned image: firmware trust failure in isolation.
- Shared device token accepted by another owned device: tenant-style identity confusion.

### Worked assurance case

A laboratory update verifier reports that an unapproved synthetic manifest was rejected and the previous approved version remains selected. This is evidence for that verifier's stated policy, not proof of a whole device's secure boot chain. Missing device-specific safety documentation must remain an unresolved prerequisite.

**Decision rule:** distinguish a documented control defect, expected behavior, insufficient evidence and a confirmed defect in a synthetic fixture. Never infer production impact from the fixture alone.

## Remediation

Enforce signed updates with rollback protection, unique credentials and disabled production debug.

## Regression Testing

Attempt the same update, command and identity reuse after the fix on the same lab unit.

### Acceptance and regression contract

Preserve positive and negative local controls; record version, policy identifier, fixture provenance, expected result, actual result and remaining coverage gaps. A passing test covers only its stated invariant. P04 remains read-only; changes to real deployments require separate owner authorization and rollback.

## References

[NIST SSDF 1.1](https://csrc.nist.gov/pubs/sp/800/218/final) for development lifecycle context. Device firmware and physical safety require vendor-specific requirements and specialist review.


MITRE CWE, NIST SSDF, OWASP IoT guidance; consult `references/platforms/containers/`.

Prefer a device you own or a lab instance supplied for testing. Do not disrupt a
production device or any service it controls. Each row is a hypothesis, not a finding.

| Class | Signal from surface | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Unauthenticated management interface | Device web UI without login | Authentication: configuration readable or writable anonymously | Observe which pages are reachable read-only | Interface intentionally local-only with network isolation |
| Default / weak credential | Vendor default documented publicly | Authentication: shipped credential still active | Verify only on an owned lab device | Credential changed on the tested unit |
| Local API / MQTT / CoAP | Local service or broker endpoint | Authorization: unauthenticated topic or command access | Subscribe to non-sensitive topics on an owned device | Authentication and topic ACLs enforced |
| Firmware / OTA exposure | Firmware download or update endpoint | Integrity: unsigned or mutable update artifact | Inspect metadata and signatures without applying updates | Signed and integrity-checked |
| Config / backup disclosure | Backup file or config endpoint | Tenant: credentials or topology exposed to anonymous reader | Read only on an owned device; redact before storage | File contains no secrets or is access-controlled |
| UPnP / NAT traversal | External port mapping exposed | Authorization: internal service reachable from Internet | Observe published mappings | Mapping restricted to intended service |
| Debug / physical interface | Serial, JTAG, or debug port | Authentication: shell or memory access without controls | Inspect an owned device only | Debug disabled in production build |
| Device identity / cloud linkage | Device token or shared identity in config | Tenant: one device acts as another | Compare identities on owned devices | Per-device credentials enforced by backend |
| Transport security gap | Plaintext telemetry or missing verification | Integrity: commands can be modified in transit | Observe transport on owned network | TLS enforced with certificate validation |

IoT research often crosses physical and cloud boundaries. Record which domain produced the
candidate and keep every probe within the written authorization.
