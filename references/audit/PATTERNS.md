---
id: zs.ref.audit.patterns
name: language-audit-patterns
version: 0.1.0
canonical_source: true
---

# Multi-Language Audit Patterns

Python is the primary reference language. TypeScript/JavaScript, Go, and Bash are
supporting languages. A pattern is a prompt to trace reachability, never a finding.

## Python

| Signal | Verification question | Common false positive |
|---|---|---|
| `eval`, `exec`, `pickle.loads`, `yaml.load` | Can attacker-controlled data reach the call? | Constant input or safe loader |
| `subprocess` with `shell=True` or string command | Is any argument user-controlled? | Fixed command list |
| Raw SQL or string-built queries | Is input concatenated into the query? | Parameterized query |
| Template rendering with user input | Is autoescape disabled or input marked safe? | Escaped by default |
| `debug=True` or verbose error pages | Is it enabled in production config? | Development-only setting |
| Deserialization of cookies or tokens | Is the payload signed and validated? | Signed session payload |
| File path built from request input | Is the path normalized and confined? | Allowlisted basename |

## TypeScript / JavaScript

| Signal | Verification question | Common false positive |
|---|---|---|
| `dangerouslySetInnerHTML`, `innerHTML` | Is user input sanitized before render? | Sanitizer applied upstream |
| `child_process.exec` with template strings | Is the string user-controlled? | Fixed command |
| Object merge with `__proto__` or untrusted keys | Can a prototype key reach the merge? | Frozen or validated object |
| CORS origin reflection | Are credentials allowed with a reflected origin? | Strict allowlist |
| Token verification skipped or audience ignored | Is verification enforced by middleware? | Verified at gateway |
| Redirect target from request parameter | Is the destination allowlisted? | Fixed internal route |

## Go

| Signal | Verification question | Common false positive |
|---|---|---|
| `template.HTML` on user input | Is the input escaped before conversion? | Static markup |
| `exec.Command` with request-derived arguments | Is the command or argument user-controlled? | Fixed executable with allowlisted args |
| Path built from request input | Is it confined to an intended root? | `filepath.Clean` with confinement |
| Unsafe pointer or reflection use | Can attacker input influence it? | Internal-only helper |
| Missing timeout on outbound client | Is the endpoint attacker-influenced? | Controlled internal call |

## Bash and automation

| Signal | Verification question | Common false positive |
|---|---|---|
| Unquoted variable expansion | Can the value contain spaces or metacharacters? | Fixed internal constant |
| `eval` or command substitution on input | Is input validated? | Trusted build variable |
| Piping remote content to a shell | Is the source authenticated and immutable? | Pinned internal artifact |
| World-writable output path | Can another local user replace the file? | Isolated CI workspace |

## Configuration (YAML / TOML / JSON)

| Signal | Verification question |
|---|---|
| Wildcard permissions or roles | Is the role actually granted to untrusted principals? |
| Debug or telemetry flags | Are they enabled in production? |
| Hardcoded endpoint or credential | Is the value live and in scope? |
| Overly broad CORS or trust lists | Are credentials permitted cross-origin? |

Every candidate from this reference must pass `zs.ref.audit.reachability` before it
becomes a source lead.
