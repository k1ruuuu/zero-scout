---
id: zs.ref.controls.platform
name: platform-control-assurance
version: 0.1.0
canonical_source: true
---

# Mobile, Network and Cloud Protection Assurance

## Security model

Protection authority depends on the platform. Android and iOS use OS-mediated isolation, application identity and permission models; network devices apply connectivity policy; cloud services evaluate identity and resource policy. A mobile app's client hardening does not substitute for service authorization, and a network denial does not establish application authorization. Document the approved threat model including device state, identity, build, resource hierarchy and intended operation.

## Android and iOS

For Android, review release manifest, target API, app identity, permissions and storage policy together. For iOS, review signed entitlements, sandbox and data access groups, Data Protection and Keychain policy. In both platforms, transport trust, local authentication and remote authorization are distinct. Code integrity and anti-tampering controls provide defense in depth and must not be treated as the entire security model. A test-device artifact without representative release configuration leaves deployment applicability unresolved. Do not disable or evade platform protections.

## Network and cloud

Firewall and network policies govern connectivity; service identity governs which operations are allowed. The owner should supply effective policy and topology, including relevant management/data-plane roles. AWS, Azure and GCP have provider-specific resource/identity models; Kubernetes admission, authorization and network enforcement have separate responsibilities. A declared policy is not proof of its effective implementation. Use authorized owner exports and local policy fixtures only, never access discovered credentials or other tenants.

| Platform | Owner evidence | Synthetic regression objective | Caveat |
|---|---|---|---|
| Android | Merged release manifest, approved caller policy | Permitted application context remains permitted; unrelated context denied | Development build may differ |
| iOS | Signed entitlements, sharing and protection policy | Intended data group access preserved | Device state matters |
| Network | Approved connectivity matrix, effective configuration | Local policy evaluator matches allowed edges | Does not prove application authorization |
| AWS | Applicable identity and resource policy, approved scope | Owner-provided decisions match intended resource rights | Service-specific evaluation applies |
| Azure | Tenant, role assignment and resource policy | Management and data permission distinction preserved | Inheritance and service scope matter |
| GCP | Resource hierarchy, identity and policy evidence | Synthetic resource decisions honor assigned policy | Dynamic conditions may be unmodeled |
| Kubernetes | RBAC, admission and network enforcement records | Intended workload policy holds in local fixtures | Network implementation must support enforcement |

## Evidence and false conclusions

A public identifier in a mobile package is not automatically a credential. A device-side denied operation does not establish backend safety. An intentionally public service may match policy. A local policy simulation without effective configuration is a design result, not proof of runtime enforcement. An absence of certificate pinning does not alone demonstrate a trust violation; assess the documented threat model and actual approved trust policy.

Synthetic example: an iOS test report records a private fixture accessible to an approved app group; policy allows that group. That is expected behavior. Another report omits the effective signed entitlements for a release build. Its release applicability is unresolved. Keep the approved sharing path and request representative owner artifacts rather than removing the platform control.

## Remediation and regression

Enforce access at the authoritative layer, limit privileges and sharing, verify release configurations and maintain positive and negative policy fixtures. Review platform versions and document intended compatibility. An owner should implement the regression assertions in their controlled application or policy repository. This reference does not authorize modifying packages, intercepting protected traffic or circumventing runtime restrictions.

## References

- [OWASP MASVS RESILIENCE](https://mas.owasp.org/MASVS/11-MASVS-RESILIENCE/): defense-in-depth and threat-model context.
- [Android security guidance](https://developer.android.com/privacy-and-security/security-tips).
- [Apple Platform Security](https://support.apple.com/guide/security/welcome/web).
- [Kubernetes security checklist](https://kubernetes.io/docs/concepts/security/security-checklist/).
- Provider documentation for the exact resource, service and deployed configuration; no provider-wide conformity claim is made.
