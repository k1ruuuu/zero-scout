---
id: zs.rules.authorization
name: authorization-gate
version: 0.1.0
canonical_source: true
applies_to: [zs.core]
---

# Authorization Gate

## Rule

Active security testing requires explicit, written authorization covering the target,
the test window, and the permitted techniques. "It is on the internet" is not
authorization. A bug bounty program page is authorization only for the assets and rules
it lists.

## Required before active testing

- [ ] Written scope or rules of engagement exists and is read.
- [ ] Every target in the test plan maps to an in-scope asset.
- [ ] Exclusions, forbidden techniques, and rate limits are known.
- [ ] Test identities are owned by the tester (dedicated test accounts).
- [ ] A stop condition and an escalation contact are recorded.

## Permitted without explicit authorization

- Reading public documentation, public certificates, and public program pages.
- Reasoning about architecture for planning.

Not permitted: port scanning, automated fuzzing, login attempts, exploitation, social
engineering, or any request designed to change server state.

## Stop conditions

Stop active testing immediately if:

- The target resolves to an unlisted owner or a third-party service.
- Real user data appears in a response and must be handled.
- The asset is production-critical and the rules of engagement exclude it.
- Testing causes degradation, however minor.
- Scope cannot be confirmed.

## Escalation

Record: timestamp, target, observed behavior, reason for stopping, and the contact used.
Resume only after written clarification. Never self-authorize an expansion of scope.

## Logging

Keep a chronological activity log. It is part of the evidence bundle and protects both
the researcher and the asset owner.
