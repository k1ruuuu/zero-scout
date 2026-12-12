---
id: zs.ref.foundaries.boundaries
name: security-boundaries
version: 0.1.0
canonical_source: true
---

# Security Boundaries

A boundary is a line the system promises to enforce. A vulnerability exists when an actor
crosses it, not merely when a scanner observes something unusual.

## Boundary classes

| Class | Promise | Failure question |
|---|---|---|
| Authentication | Identity is proven before privileged state | Can an anonymous actor act as an authenticated one? |
| Authorization | Identity may only touch permitted objects and functions | Can A act on B's object or function? |
| Tenant isolation | Organizations cannot see each other's data | Can tenant A read tenant B's record? |
| Confidentiality | Protected information remains visible only to permitted principals | Is information disclosed outside the documented policy? |
| Integrity | Untrusted input cannot change trusted state | Can input alter a decision or stored value? |
| Availability | Bounded input consumes bounded resources | Can a small request exhaust a shared resource? |
| Money | Financial state changes only through authorized flows | Can value change without the authorized transaction? |
| Physical safety | A device cannot harm its environment | Can a digital input cause an unsafe physical act? |

## Evidence standard

Name the boundary before the technique. Show the actor position, the crossing, and the
consequence. A banner, version, error, or missing header does not cross a boundary by itself.
