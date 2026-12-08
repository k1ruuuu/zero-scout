---
id: zs.ref.foundations.evidence
name: evidence-quality
version: 0.1.0
canonical_source: true
---

# Evidence Quality

Evidence is what lets an independent reviewer repeat the finding without trusting the
researcher's narrative.

## Quality ladder

| Level | Evidence | What it proves |
|---|---|---|
| 0 | Tool label or version banner | Nothing about a boundary |
| 1 | Single response difference | A hypothesis worth testing |
| 2 | Differential observation with owned contexts | A boundary candidate |
| 3 | Clean-state reproduction with control artifact | A reproducible boundary crossing |
| 4 | Impact statement tied to level 3 evidence | A submittable finding |

## Discipline

- Normalize timestamps to UTC and record the source timezone.
- Keep request, response, source commit, and validation references distinct.
- Hash artifacts; a hash proves byte equality, not authenticity or redaction.
- Never copy real user data into evidence; redact before hashing when required.
- If the evidence cannot reach level 3, the validation gate must fail.
