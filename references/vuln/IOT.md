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

### Device lifecycle and physical threat model

IoT products often have a long support lifecycle and several independently administered components: hardware and firmware, local management, provisioning service, message broker, cloud account and update infrastructure. Document which principal owns each, what data and control commands it may access, and how that authority changes during installation, transfer, maintenance and decommissioning.

A secure boot chain and an authenticated update process are related but distinct. Secure boot checks authorized code at startup; update verification checks authenticity and integrity of a candidate release; rollback policy determines whether older software is still acceptable. Failure handling should preserve safe operation and recovery. The owner should define supported versions, signing-key lifecycle and emergency update policy. Physical interface exposure must be interpreted against the device's intended deployment and threat model.

Device identity should be specific to the device and bind to its approved ownership lifecycle. Broker topic policy and cloud authorization should restrict access according to device identity and role. Local isolation is defense in depth, not a replacement for authenticated management when the threat model includes nearby untrusted principals. Safety-critical devices require separate hazard analysis and owner-approved specialist testing.

## Classification

Use `zs.ref.taxonomy.registry` with CL-IOT or a more specific concrete weakness and CL-CLOUD where appropriate. CL-NDAY is advisory metadata, not a candidate class. Keep physical safety claims separate and supported by appropriate evidence.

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

### Lifecycle control matrix

| Stage | Control | Owner evidence | Local regression |
|---|---|---|---|
| Manufacturing | Trusted release and unique identity | Build provenance and provisioning policy | Synthetic identity uniqueness |
| Provisioning | Approved ownership binding | State diagram and account policy | Expected transitions only |
| Operation | Scoped command and telemetry policy | Broker and cloud permissions | Mock policy decisions |
| Update | Authenticated release and version policy | Signing metadata and update design | Synthetic release acceptance/rejection |
| Recovery | Safe fallback and authorized recovery | Recovery specification | Mock recovery state transitions |
| Ownership transfer | Revocation and re-enrollment | Transfer policy | Previous synthetic owner no longer authorized |
| Decommissioning | Data and identity retirement | Retention and disposal policy | Local policy lifecycle assertions |

Avoid operating actuators, modifying device firmware or interacting with production hardware as an evidence shortcut. A safety claim requires evidence appropriate to the device and hazard, not an assumption based on a software class.

## Evidence Requirements

Show device identity, the update or command path, and the resulting state change on the
owned device. A physical safety claim needs a safety-specific observation.

### Control-assurance interpretation

Physical isolation is not equivalent to identity assurance. Distinguish a signed release, accepted version policy, actual loaded firmware and physical safety. Assess supplied release records without altering devices or firmware. See zs.ref.controls.lifecycle and `zs.ref.controls.evidence`. These references do not authorize overcoming protections. In legacy lookup tables, a kill criterion is only valid with independent evidence of the assessed hypothesis; a blocked or identical response alone is inconclusive.

## False Positive

A local-only service explicitly permitted by the documented threat model with verified effective controls, a default credential already changed on the assessed unit, or an unsigned artifact that never reaches the approved update path.

## False Negative

Update checks may run only at boot; debug ports may be physically disabled but logically enabled.

## Impact Analysis

Separate confidentiality/integrity consequences from physical safety consequences. Quantify
which devices share an identity or firmware image.

## Lab Case Studies

- Local interface accepting commands without auth on a lab device: management boundary crossed.
- Update endpoint accepting an unsigned image: firmware trust failure in isolation.
- Shared device token accepted by another owned device: tenant-style identity confusion.

## Remediation

Enforce signed updates with rollback protection, unique credentials and disabled production debug.

## Regression Testing

Attempt the same update, command and identity reuse after the fix on the same lab unit.

### Case interpretation

An invented sensor supports two synthetic owners over its lifetime. The owner-approved policy requires previous access to be revoked after transfer. A local identity-lifecycle test shows the previous owner is denied but does not cover cached cloud grants. Mark the latter unverified. Remediation should address all relevant identity consumers and preserve the legitimate new owner's access. Keep physical safety and availability requirements separate from confidentiality and authorization conclusions.

Reference: [NIST SSDF v1.1](https://csrc.nist.gov/pubs/sp/800/218/final) for development lifecycle practices and applicable device/vendor security requirements. SSDF is not a device safety certification.

## References

MITRE CWE, NIST SSDF, OWASP IoT guidance; consult `references/platforms/containers/`.

Prefer a device you own or a lab instance supplied for testing. Do not disrupt a
production device or any service it controls. Each row is a hypothesis, not a finding.

| Class | Signal from surface | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Unauthenticated management interface | Device web UI without login | Authentication: configuration readable or writable anonymously | Observe which pages are reachable read-only | Owner-approved local threat model and independently verified access policy establish intended behavior; isolation alone does not establish authentication |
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
