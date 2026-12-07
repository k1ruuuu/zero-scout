---
id: zs.ref.reporting.style
name: report-style
version: 0.1.0
canonical_source: true
---

# Report Style and Structure

## Title formula

```
<Vulnerability Class> in <Asset / Component> allows <Concrete Impact>
```

Keep the title specific. Name the component and the boundary crossed, not generic labels.

## Section order

1. **Summary** — two sentences: boundary crossed + what an attacker actually achieved.
2. **Impact** — observed consequences for users, data, integrity, availability, or money.
3. **Chain** (if applicable) — numbered links, each proven in P06.
4. **Reproduction** — preconditions, owned test roles, numbered steps, observed output.
5. **Evidence** — redacted artifacts with timestamps and labels.
6. **Remediation** — root-cause fix and verification check.

## Tone

- Direct, neutral, and verifiable.
- Short sentences; one claim per sentence.
- Never blame developers or use dramatic language.
- State environment (`production` vs `staging`) explicitly.
