# Remediation Notes

Remediation is tied to root cause, not to the symptom used in the PoC.

## Structure

- State the invariant that must hold after the fix.
- Name the control that enforces it.
- Identify every place the control must be applied (shared helper vs per-route).
- Describe a regression check that would fail if the control regresses.

Do not recommend suppressing scanner output or hiding errors as a fix.
