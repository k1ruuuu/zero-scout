---
id: zs.ref.controls.waf
name: waf-control-assurance
version: 0.1.0
canonical_source: true
---

# WAF Architecture and Compensating Controls

## Security model

A web application firewall evaluates HTTP traffic according to policy. A CDN, reverse proxy, application gateway and application can each generate a denial; these components may be combined in a product but have distinct responsibilities. NGINX is a web server/reverse proxy, not inherently a WAF. A WAF engine such as ModSecurity can use rule collections such as OWASP CRS. A rule collection is not itself a network topology or a guarantee of enforcement.

Detection, decision, enforcement and telemetry are separate. A detection event records a policy match; the final enforcement decision may be allow, deny or observation-only according to the approved configuration. A response code does not identify the decision maker. Record effective mode and deployment revision from the owner; do not fingerprint active controls or derive ways around them.

## Mechanisms and design tradeoffs

A WAF applies generic traffic policy at an application-facing boundary. Application-specific semantics remain the responsibility of the application: a WAF cannot generally infer the correct owner of a record or the valid price of an order. Rule-based filtering can incorrectly reject legitimate content or fail to detect a prohibited case. Operational review balances security requirements, service availability, false alarms and evidence privacy. Rule management requires ownership, change review, a versioned policy, controlled rollout and a documented rollback plan.

Virtual patching is an interim compensating control. The remediation owner should track the underlying defect and remove the temporary dependency on external filtering only through approved change management after validating the actual fix. A correctly enforced compensating control can reduce exposure without proving the underlying implementation has been corrected. A WAF alert is not evidence of SQL injection; SQL injection is an unsafe query interpretation defect, while WAF behavior concerns the edge policy.

## Control assurance matrix

| Property | Owner-supplied artifact | Local acceptance criterion | Inference limit |
|---|---|---|---|
| Policy identity | Approved policy and deployment record | Fixture uses specified policy revision | Not proof of every deployment |
| Enforcement mode | Configuration and decision record | Synthetic denied case remains denied | Alert alone does not establish block |
| Legitimate traffic | Owner-approved non-sensitive fixtures | Intended operations remain available | Limited to represented cases |
| Detection quality | Labeled offline decision corpus | False alarms and misses measured | Corpus distribution may differ from production |
| Root-cause fix | Application review and regression report | Query/data separation maintained | Edge policy does not fix query code |
| Operational accountability | Change approval and retention policy | Revision, decision and timestamp correlate | No raw sensitive request data needed |

## Evidence and interpretation

A 403 response indicates refusal, not necessarily WAF. A redacted event attributed to an approved WAF policy and correlated to a particular supplied observation can support a block attribution. Missing telemetry is uncertainty, not evidence of permission or of a defeated control. Evidence should contain sanitized correlation identifiers, decision labels and version information, not raw rule expressions, secrets or live request details.

Synthetic case: a training portal owner supplies an offline record showing both legitimate fixture requests were denied, with an approved rule decision attached. The reviewer records a possible false alarm for the documented legitimate operation and an unresolved application hypothesis. The correct next step is owner-side policy review and regression of legitimate functionality, not another attempt against the protected service.

## Remediation and regression

Maintain defense in depth: application-level typed query binding, server-owned authorization, contextual rendering and business invariants. Require an approved local corpus with legitimate allow and policy-defined deny expectations. Record confusion counts per policy revision, the corpus provenance and limitations. A local result is not a live-target coverage claim. Keep the deployed protection intact during review.

## References

- [NGINX project](https://nginx.org/en/): server and reverse proxy roles.

- [OWASP CRS project](https://owasp.org/projects/crs): rule collection and project scope.
- [OWASP ModSecurity developer guide](https://devguide.owasp.org/en/09-operations/03-modsecurity/): engine and deployment configuration context.
- [OWASP Virtual Patching](https://cheatsheetseries.owasp.org/cheatsheets/Virtual_Patching_Cheat_Sheet.html): compensating control lifecycle.
- [RFC 9110, section 15.5.4](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.4): HTTP refusal semantics.

The OWASP pages are living guidance; record the actual reviewed engine/ruleset revision for implementation-specific claims.
