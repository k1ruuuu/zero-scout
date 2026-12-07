---
id: zs.rules.active-safety
name: active-safety
version: 0.1.0
canonical_source: true
applies_to: [zs.core, zs.phase.enumeration]
---

# Active Safety

## Rule

Active observation is allowed only inside written authorization, inside a declared request
budget, and with non-destructive techniques. Authorization for a program is not
authorization for every asset discovered inside it.

## Before the first active request

- [ ] `authorization_ref` is recorded for each target asset.
- [ ] Request budget, concurrency cap, and time window are written down.
- [ ] Stop thresholds are defined (latency, error rate, unexpected data).
- [ ] Test accounts are dedicated and controlled by the tester.
- [ ] Forbidden techniques from the rules of engagement are listed.

## Allowed

- Reading responses from in-scope assets.
- Enumerating paths, parameters, methods, services, and public metadata.
- Observing behavior with test accounts.

## Not allowed

- Creating, updating, or deleting records on the target.
- Uploading files or executing commands.
- Guessing credentials or reusing found secrets.
- Injection payloads with side effects.
- Load testing, flooding, or any availability-affecting technique.
- Following a redirect into an out-of-scope destination without re-checking scope.

## Stop conditions

Stop immediately if:

- Response latency or error rate rises above the declared threshold.
- Real user data or a credential appears in a response.
- The asset owner or an error indicates the activity is unwanted.
- Scope becomes ambiguous at any point.

Record the timestamp, target, and reason. Resume only after the condition is resolved.

## Logging

Keep a chronological log of active requests, their budget consumption, and stop events.
Label each finding in the surface map with its `source` so passive observations are never
presented as active results.
