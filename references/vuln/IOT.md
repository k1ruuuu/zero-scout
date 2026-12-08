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

## Classification

Use `zs.ref.taxonomy.registry` with CL-CLOUD for cloud linkage and CL-NDAY for known firmware
advisories; keep physical-safety observations in a separate finding.

## Root Cause

Unauthenticated local interfaces, unsigned or rollback-able updates, shared device identity,
and debug interfaces enabled in production builds.

## Preconditions

Owned device or lab instance, written scope covering physical testing, and an isolated
network. Do not disrupt production devices.

## Security Controls

Signature verification, secure boot, rollback protection, unique per-device credentials,
provisioning revocation, network isolation and safety interlocks.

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

## Remediation

Enforce signed updates with rollback protection, unique credentials and disabled production debug.

## Regression Testing

Attempt the same update, command and identity reuse after the fix on the same lab unit.

## References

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
