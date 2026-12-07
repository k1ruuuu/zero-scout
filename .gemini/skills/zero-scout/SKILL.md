---
name: zero-scout
description: Authorized security research and bug bounty workflow for reconnaissance, vulnerability hypothesis development, source auditing, risk-tiered validation, evidence handling, and reporting. Use when investigating security issues within an explicitly authorized scope.
---

# Zero-Scout for Gemini CLI

This is the native Agent Skill entry point. Load the canonical methodology at
skills/zero-scout/SKILL.md and follow the phase graph at workflows/phase-graph.yaml.

Before active testing, load and enforce:
- skills/zero-scout/rules/AUTHORIZATION.md
- skills/zero-scout/rules/ACTIVE-SAFETY.md
- skills/zero-scout/rules/POC-DISCIPLINE.md

Use the canonical workflows, schemas, references, and templates in the repository.
Do not treat this pointer as authorization. If scope or permitted technique is unclear,
stop and request written clarification.
