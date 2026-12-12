---
id: zs.ref.platform.containers
name: containers-context
version: 0.1.0
canonical_source: true
---

# Containers Context

Load with `zs.ref.vuln.cloud`.

- Image provenance, runtime privileges, namespaces and mounted sockets.
- Orchestration identity and admission controls.
- A public image scan result is a lead, not proof of a boundary crossing.

## Trust model and image lifecycle

Container isolation relies on kernel and runtime controls; it is not equivalent to a separate VM. Treat build inputs, image registry, deployer, workload and host as separate principals. Pin approved image digests, review provenance and maintain dependency updates. Keep credentials out of image layers and build logs.

## Runtime control design

Use a non-root identity where practical, narrowly scoped capabilities, appropriate seccomp and MAC policy, read-only filesystem where compatible, constrained mounts, and limited service identities. Host sockets and privileged runtime settings should have explicit owner justification. In Kubernetes, enforce appropriate Pod Security Standards and RBAC. A namespace does not by itself isolate network traffic or host resources.

## Evidence and regression

Review the effective deployment manifest and runtime policy, not only Dockerfile defaults. Verify controls in local synthetic deployment tests, including permitted workloads and denied privileged configurations. An image advisory is an applicability lead until the deployed artifact and affected configuration are established. No container breakout or real host manipulation is part of this reference.

## Reference

[Kubernetes security checklist](https://kubernetes.io/docs/concepts/security/security-checklist/)
