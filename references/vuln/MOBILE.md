---
id: zs.ref.vuln.mobile
name: mobile-playbook
version: 0.1.0
canonical_source: true
domain: mobile
---

# Mobile (Android / iOS) Playbook

## Overview

Mobile findings may be local or server-backed. Android and iOS differ in sandbox, intent
delivery, storage and identity mechanisms; load the matching platform context.

## Security Model

The app is a principal with permissions; other apps, local storage, the network and the
backend are separate trust boundaries. A local boundary can be violated without a server.

## Technical Background

Android uses exported components, intents, providers and permissions; iOS uses entitlements,
app groups, Keychain, universal links and URL schemes. WebViews and certificate pinning
change how content and transport trust are decided.

### Android security model

Android isolates apps with UIDs and permissions. An exported component is an intentional IPC entry point only if its caller and permitted operation match the design. Prefer non-exported components for internal functionality and enforce permissions plus object-level authorization where sharing is intended. Review intent and URI handling, provider grants, backup policy, app-specific storage, Keystore-backed key protection and the release manifest. A key held by Android Keystore is not a substitute for access control over plaintext data. Consult [Android component access control](https://developer.android.com/privacy-and-security/risks/access-control-to-exported-components) and the platform guide in references/platforms/android/.

### iOS security model

Review entitlements, signing, App Groups, Keychain access groups, Data Protection classes, Universal Links, custom URL schemes and WKWebView configuration separately. App Groups permit intentional sharing, so a shared container is not automatically a defect. Keychain accessibility must match the application's background and unlock requirements. ATS is a transport policy; optional pinning depends on the threat model and service lifecycle. Server-side authorization remains necessary for remote operations but is independent of local confidentiality. See references/platforms/ios/.

For both platforms, compare release versus debug build settings, target OS, backup behavior and device threat model before making claims. Regression evidence should include the build identity and a clean, controlled device. A modified or rooted device is not evidence of an ordinary unprivileged app's access without an appropriate threat model.

### Advanced mechanism and trust model

A mobile threat model must name the relevant principal: ordinary application, device user, remote peer, privileged device operator or backend service. Separate local storage, inter-app communication, network trust, UI lifecycle and remote authorization. A local boundary can be violated independently of server behavior. Rooted or modified device assumptions require explicit owner agreement and must not be generalized to ordinary device configurations.

## Classification

Use `zs.ref.taxonomy.registry` and the platform directories. Local data exposure is a valid
boundary crossing; CWE hints are supporting metadata, not the class itself.

## Root Cause

Over-broad component export, inadequate local data protection, trusting deep-link input, or assuming
client-held privilege flags are authoritative.

## Preconditions

Authorized test package, pinned build, controlled device or emulator, and owned accounts.
Do not reuse credentials or data captured from another user.

**Phase boundary:** P04 is read-only and limited to authorized source/configuration review or already supplied redacted observations. State-changing checks, if required, are P06 only, with explicit written authorization, isolation, owner review and cleanup obligations. No live exploitation, credential reuse, real user data or destructive activity is authorized by this playbook.

## Security Controls

Least-privilege manifest/entitlements, sandbox-safe storage, input validation on deep links,
WebView origin restrictions, and transport trust verified by the platform.

### Advanced control assurance

| Control area | Design invariant and rationale | Defensive verification evidence |
|---|---|---|
| Android component isolation | Review exported activities, services, receivers and provider permission policy; intentional IPC needs explicit caller and operation rules. | Use release manifest and local synthetic app tests supplied by the owner; distinguish declared components from privileged behavior. |
| iOS app sharing | Entitlements, App Groups and Keychain access groups authorize intended sharing. Review group membership, accessibility and device-lock requirements. | Use signed-build entitlement records and synthetic storage tests; do not infer unauthorized access from group membership alone. |
| Sensitive data lifecycle | Classify local files, backup, clipboard, logs, notifications and cached data; minimize retention and apply appropriate protection. | Review release-build data inventory and local synthetic log/storage assertions without collecting actual secrets. |
| Deep links and navigation | Android App Links and iOS Universal Links establish intended association; protected actions still need application policy checks. | Use local navigation contract tests and approved association metadata, not external link manipulation. |
| Transport trust | Platform certificate validation and trust configuration establish transport identity. Optional pinning depends on threat model and operational lifecycle. | Review release transport policy and local mocked trust-validation results; distinguish hardening from demonstrated confidentiality failure. |
| Embedded web content | WebViews and native bridges require clear content trust, navigation policy and narrow capabilities. | Review application-owned configuration and local approved-content rendering assertions. |
| Backend authorization and build integrity | Client-held role flags are not authoritative for server decisions; release signing and build provenance protect a separate boundary. | Review local policy fixtures, signed release metadata and dependency inventory. |

## Evidence Requirements

Show the local artifact, the cross-app or cross-user access path, and the before state.
Absence of pinning is a hardening gap unless a downgraded trust decision is demonstrated.

## False Positive

A hardcoded public identifier, a debug build exception, or an unexported component with no
reachable caller.

## False Negative

iOS app group sharing and Android content providers can be missed by static review alone;
server behavior may hide a client-side defect.

## Impact Analysis

State affected local data, other apps reached, or privileged in-app action triggered. A
server-side consequence is not required.

## Lab Case Studies

- Exported activity reached by a second owned app: local authorization boundary crossed.
- Unencrypted token in app storage read by a test harness: local confidentiality failure.
- Deep link reaching a protected screen without re-auth: client-side flow bypass.

### Worked assurance case

A synthetic iOS app shares preferences with a companion app through an owner-approved App Group; the fixture confirms only intended fields are present. This is expected sharing. A debug-only diagnostic log is not proof that the release build exposes data. If the production-signed configuration is absent, preserve uncertainty and request release evidence.

**Decision rule:** distinguish a documented control defect, expected behavior, insufficient evidence and a confirmed defect in a synthetic fixture. Never infer production impact from the fixture alone.

## Remediation

Reduce exports, use platform keystores, validate deep-link input, and enforce privilege on
the server where applicable.

## Regression Testing

Rebuild with the fix and replay the same intent, deep link and local-read case on a clean device.

### Acceptance and regression contract

Preserve positive and negative local controls; record version, policy identifier, fixture provenance, expected result, actual result and remaining coverage gaps. A passing test covers only its stated invariant. P04 remains read-only; changes to real deployments require separate owner authorization and rollback.

## References

[OWASP MASVS control groups](https://mas.owasp.org/MASVS/03-Using_the_MASVS/) for storage, crypto, authentication, network and platform control context. Use the Android/iOS vendor documentation corresponding to the supported OS versions.


OWASP MASVS, OWASP MASTG, MITRE CWE; see `references/platforms/android/` and `ios/`.

Applies to applications you are authorized to analyze. Static inspection of a test package
is preferred; no credential reuse or real user data. Each row is a hypothesis, not a finding.

| Class | Signal from surface | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Exported component | Activity, service, or provider exported in manifest | Authorization: external app triggers internal action | Read manifest/entitlements; observe which components are exported | Exported component has no privileged capability |
| Deep link / URL scheme | Custom scheme or universal link handler | Authentication/authorization: external link reaches protected flow | Open inert test links on a controlled device | Handler validates origin and requires authenticated session |
| Hardcoded secret | Key, token, or endpoint string in package | Authentication: a live credential grants unintended access | Extract and classify locally; never authenticate with it | Value is a public identifier or already rotated/inactive |
| Insecure local storage | Plaintext file, database, or preferences | Tenant: another local app or backup can read session data | Inspect test-device storage owned by the tester | Data protection appropriate to documented local threat model |
| WebView / JS bridge | WebView with exposed bridge or file access | Integrity: remote content reaches native privileged calls | Review authorized source/config; observe with inert local page | Bridge restricted to trusted origins |
| Certificate pinning / ATS | Pin set or transport exceptions | Authentication: interception changes a trust decision | Document configuration from the package | Absence of pinning alone is a hardening gap, not a finding; show a downgraded trust decision |
| Client-side authorization | Role or entitlement flags held in the app | Authorization: client flag controls server behavior | Compare server responses with different owned accounts | Server re-checks entitlements on every request |
| Logging / clipboard leakage | Sensitive value written to logs or pasteboard | Tenant: other apps or observers read the value | Observe on a controlled test device | No sensitive value emitted |
| Background service exposure | Service or receiver triggered by broadcast | Authorization: external trigger reaches privileged action | Review declared receivers and permissions | Signature-level permission required |

A package finding is a lead until a concrete boundary is demonstrated. The boundary may be
local: another app reading unprotected data, a broken sandbox/permission isolation, or a
deep link reaching a protected in-app action. A server-side boundary is not required for a
valid mobile vulnerability. P06 owns impact proof; this playbook only structures hypotheses.
