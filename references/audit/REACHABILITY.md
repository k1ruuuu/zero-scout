---
id: zs.ref.audit.reachability
name: reachability-analysis
version: 0.1.0
canonical_source: true
---

# Reachability Analysis

A grep hit is a starting point. Reachability decides whether it matters.

## Entry points

| Kind | Example |
|---|---|
| HTTP handler | Route, controller, server action, middleware |
| CLI command | Subcommand or script entry function |
| Message consumer | Queue subscriber, event listener, webhook receiver |
| Scheduled job | Cron task, periodic worker |
| Mobile component | Exported activity, service, deep-link handler |
| Device interface | Local API, management endpoint, firmware hook |

## Call-path checks

1. Start at the actor-controlled entry point.
2. Follow calls to the suspicious sink, including indirect calls and dependency injection.
3. Record each authorization or validation gate on the path.
4. Record configuration that can change the path at build or runtime.
5. Stop when the sink is reached or the path ends.

## Gating questions

- Is authentication or authorization middleware applied to this route?
- Is the feature behind a flag that is off in production?
- Does an environment or build setting remove this code?
- Is the module imported and registered at startup?
- Is the path reachable only from tests, fixtures, or development tooling?

## Classification

- **confirmed** — all gates resolved and the path is live.
- **uncertain** — a gate or registration cannot be resolved from source.
- **dead-code** — no live entry point reaches the sink.
- **test-only** — reachable only from test scaffolding.

## Common false positives

- Pattern in generated code or vendored dependency.
- Dangerous API called with a constant, not user input.
- Sanitization applied in a wrapper outside the searched file.
- Route registered under a different prefix or disabled by config.
- Dead branch retained for compatibility.

Reachability is necessary but not sufficient. It does not prove runtime impact.
