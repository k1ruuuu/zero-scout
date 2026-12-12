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

## Platform layouts

Honor the requested layout. If the operator asks to choose, offer HackerOne,
Bugcrowd, and YesWeHack. Default to HackerOne when the prompt leaves the style
unspecified. Use the same reviewed findings and redacted evidence in every layout.

| Style | Template | Fields to check against the program form |
|---|---|---|
| HackerOne | `templates/finding.md` | Asset, weakness, severity, summary, reproduction and impact |
| Bugcrowd | `templates/finding-bugcrowd.md` | Target, overview, walkthrough and evidence. Confirm the VRT category and rating separately |
| YesWeHack | `templates/finding-yeswehack.md` | Scope, vulnerability type, CVSS and description. Add endpoint or affected part if the program requires it |

Use the program form for platform taxonomies, custom fields and attachments.

- [HackerOne submission guide](https://docs.hackerone.com/en/articles/8473994-submitting-reports)
- [Bugcrowd reporting guide](https://docs.bugcrowd.com/researchers/reporting-managing-submissions/reporting-a-bug/)
- [YesWeHack submission guide](https://helpcenter.yeswehack.io/en/articles/586823-submit-a-vulnerability-report)
