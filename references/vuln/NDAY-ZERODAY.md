---
id: zs.ref.vuln.nday
name: nday-zero-day-playbook
version: 0.1.0
canonical_source: true
domain: web
---

# N-Day and 0-Day Playbook

A version string is a lead, not a finding. A known CVE still needs a reachable affected
path and demonstrated impact.

| Class | Signal | Boundary to prove | Safe observation | Kill criteria |
|---|---|---|---|---|
| Known vulnerable component | Version banner, dependency manifest | Public component with a confirmed reachable call path | Match version against advisory from public data; locate affected path in authorized source | Version only; no reachable affected route |
| Patch-gap regression | Diff between deployed and patched version | Authentication or authorization bypass reintroduced | Compare public changelog with pinned source | Patch status unknown: mark insufficient evidence, do not kill |
| Unpatched 0-day candidate | Behavior not explained by known classes | Integrity or tenant boundary crossed by novel input | Record differential response with inert input | No observed boundary; only a hypothesis |

Never claim a CVE from a scanner label. Record the advisory ID, affected version, and the
observed path that proves reachability. P06 owns exploitation proof.
