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

### Platform-specific control ownership

Android and iOS both isolate applications but their IPC, signing, data-protection and lifecycle models are distinct. For Android, the release manifest and target API affect component visibility and permission behavior; review effective merged manifests rather than an isolated source fragment. The app's private storage, backup policy, URI grants and OS-managed key protection are separate controls. A native-to-web bridge needs an explicit trust contract for what content may call which native functions.

For iOS, signing and entitlements define capabilities, while sandbox policy and access groups govern sharing. Data Protection classes control file accessibility under device lock conditions; Keychain accessibility has its own semantics and may be affected by background execution requirements. Review the actual signed entitlements rather than assuming development settings apply to release builds.

Both platforms have link association, local authentication, application state and transport security mechanisms. A verified link association establishes a destination relationship, not authorization to change application state. A local biometric decision is not a substitute for remote authorization. Pinning may be appropriate for a documented threat model but adds key and certificate rotation obligations. Avoid treating root/jailbreak-dependent findings as ordinary sandbox violations unless that environment is explicitly in scope.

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

### Mobile security control matrix

| Control domain | Android context | iOS context | Local regression artifact |
|---|---|---|---|
| Storage | App-private files, backup policy, Keystore | Data Protection, Keychain | Synthetic data access by intended context only |
| IPC | Components, providers, permissions | Entitlements, sharing groups | Policy-approved caller access |
| Links | App Links, intent handling | Universal Links, URL schemes | Accepted and rejected synthetic destinations |
| Embedded web | WebView origin/bridge contract | WKWebView content/bridge contract | Local fixture enforces allowed content |
| Transport | Network Security Config | ATS and trust policy | Platform trust configuration test |
| Build | Merged release manifest and signing | Signed release entitlements | Build-specific policy assertions |
| Data disclosure | Logs, clipboard, notifications | Logs, pasteboard, notifications | Synthetic sensitive fields excluded |

Record target OS, build identity, signing configuration, device state and owner-defined threat model. Separate local confidentiality, local authorization and backend effects. MASVS groups provide coverage categories, not automatic severity.

## Evidence Requirements

Show the local artifact, the cross-app or cross-user access path, and the before state.
Absence of pinning is a hardening gap unless a downgraded trust decision is demonstrated.

### Control-assurance interpretation

Mobile integrity protections, transport trust and server-side authorization are distinct. A release build's denied action does not establish the underlying application control. Use approved platform and release evidence, not disabled runtime protections. See zs.ref.controls.platform and `zs.ref.controls.evidence`. These references do not authorize overcoming protections. In legacy lookup tables, a kill criterion is only valid with independent evidence of the assessed hypothesis; a blocked or identical response alone is inconclusive.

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

## Remediation

Reduce exports, use platform keystores, validate deep-link input, and enforce privilege on
the server where applicable.

## Regression Testing

Rebuild with the fix and replay the same intent, deep link and local-read case on a clean device.

### Mobile evidence judgment

An invented app intentionally stores a public help article in a shared container. This is not a local data exposure by itself. A test report showing a synthetic private note accessible outside the owner-approved access group supports a local boundary failure if the tested build and device state are representative of the stated threat model. If the report only describes an unencrypted file, the actual access policy and data sensitivity are still necessary. Remediation should reduce unnecessary sharing, preserve legitimate background functionality and verify the release configuration.

Reference: [OWASP MASVS](https://mas.owasp.org/MASVS/), [Android security guidance](https://developer.android.com/privacy-and-security/security-tips) and [Apple Platform Security](https://support.apple.com/guide/security/welcome/web). Record the applicable version of each platform control.

## References

OWASP MASVS, OWASP MASTG, MITRE CWE; see `references/platforms/android/` and `ios/`.

Applies to applications you are authorized to analyze. Static inspection of a test package
is preferred; no credential reuse or real user data. Each row is a hypothesis, not a finding.

| Class | Signal from surface | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Exported component | Activity, service, or provider exported in manifest | Authorization: external app triggers internal action | Read manifest/entitlements; observe which components are exported | Exported component has no privileged capability |
| Deep link / URL scheme | Custom scheme or universal link handler | Authentication/authorization: external link reaches protected flow | Open inert test links on a controlled device | Owner verifies link handling and operation-specific authorization against the approved policy |
| Hardcoded secret | Key, token, or endpoint string in package | Authentication: a live credential grants unintended access | Extract and classify locally; never authenticate with it | Value is a public identifier or already rotated/inactive |
| Insecure local storage | Plaintext file, database, or preferences | Tenant: another local app or backup can read session data | Inspect test-device storage owned by the tester | Data protection appropriate to documented local threat model |
| WebView / JS bridge | WebView with exposed bridge or file access | Integrity: remote content reaches native privileged calls | Review authorized source/config; observe with inert local page | Bridge restricted to trusted origins |
| Certificate pinning / ATS | Pin set or transport exceptions | Authentication: interception changes a trust decision | Document configuration from the package | Absence of pinning alone is a hardening gap, not a finding; show a downgraded trust decision |
| Client-side authorization | Role or entitlement flags held in the app | Authorization: client flag controls server behavior | Compare server responses with different owned accounts | Server re-checks entitlements on every request |
| Logging / clipboard leakage | Sensitive value written to logs or pasteboard | Tenant: other apps or observers read the value | Observe on a controlled test device | No sensitive value emitted |
| Background service exposure | Service or receiver triggered by broadcast | Authorization: external trigger reaches privileged action | Review declared receivers and permissions | Effective caller and permission policy matches intended operation |

A package finding is a lead until a concrete boundary is demonstrated. The boundary may be
local: another app reading unprotected data, a broken sandbox/permission isolation, or a
deep link reaching a protected in-app action. A server-side boundary is not required for a
valid mobile vulnerability. P06 owns impact proof; this playbook only structures hypotheses.
