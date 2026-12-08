---
id: zs.ref.foundations.threat-model
name: threat-modeling
version: 0.1.0
canonical_source: true
---

# Threat Modeling

Threat modeling chooses what to test next. It ranks paths by the boundary they can cross,
not by how Interesting a technology looks.

## Method

1. Draw the request path from external actor to protected asset.
2. Mark every trust boundary and the control that should hold there.
3. List adversaries by the position they can realistically hold.
4. Ask what breaks if each control is absent, misapplied, or inconsistent.
5. Pick the path with the clearest boundary and the least ambiguous evidence.

## Output

A ranked list of hypotheses with actor position, boundary, control under test, and the
observation that would confirm or kill it. Feed the list into `workflows/vuln-research.yaml`.
