---
id: zs.ref.vuln.iot
name: iot-playbook
version: 0.1.0
canonical_source: true
domain: iot
---

# IoT Playbook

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
