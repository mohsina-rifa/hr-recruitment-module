## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-19
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/261218-crm-sales-followups/construction/u1-foundation-access/nfr-design/reliability-design.md > Design table row R1.3 (line 12) and Start order step 2 (line 19) | Row R1.3 designs the seed as get-or-create per email, so it adds any missing seed user even when other users exist. Start order step 2 and the functional rule BR1.12 (rules.md line 103) and functional-spec.md section 8 say the seed loads only when no users exist. The design contradicts itself and the functional rule. A deleted seed user would come back on restart, and a user created later could clash with a seed email. | Make R1.3 match BR1.12: the seed command checks whether any user exists and loads the seed users only when none do. Remove the per-email get-or-create wording. | New |
| R-02 | Major | aidlc/spaces/default/intents/261218-crm-sales-followups/construction/u1-foundation-access/nfr-design/security-design.md > rows S1.3 (line 12) and S1.5 (line 14), section "Order of checks (BR1.4)" | The design does not say how CSRF (S1.5) and the 401, 403, 404 order (S1.3) work together. The framework CSRF middleware runs before the permission class, so a signed-out POST (for example logout, which must return 401 per functional-spec.md section 2) without a token could return 403 instead of 401. DRF session authentication also returns 403 rather than 401 unless an authenticate header is configured. The sentence "The order is set once in the permission class" therefore does not hold for the first check. | Add a design element stating that CSRF is enforced after the sign-in check (for example DRF session authentication with a 401 authenticate header, and CSRF enforced only for signed-in sessions). Say how the login POST obtains its token. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261218-crm-sales-followups/construction/u1-foundation-access/nfr-design/security-design.md > S1.3 row (line 12) and logical-components.md > Accounts row (line 10) | S1.3 says "one permission class", but contract C6 and logical-components list two separate checks (`require_role`, `require_owner`). The "designed once" claim holds only if the ownership check always runs the sign-in and role checks first. | State that `require_owner` calls the sign-in and role checks first, or that both share one ordered helper, so that C6 raises 401, 403, 404 in that order from either entry point. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261218-crm-sales-followups/construction/u1-foundation-access/nfr-design/security-design.md > S1.2 row (line 11) | The design adds "the same timing path for both" (running the hasher for an unknown email). S1.2 and BR1.1 require only the same 401 message. This is a small addition beyond the U1 requirement. | Either drop the timing sentence or record it as a design default that is not a requirement, as S1.4 and S1.5 are in security-requirements.md. | New |
| R-05 | Minor | aidlc/spaces/default/intents/261218-crm-sales-followups/construction/u1-foundation-access/nfr-design/observability-design.md > row O1.3 (line 12) | O1.3 logs "a request identifier", but no component creates or propagates one. The request log middleware (logical-components.md line 13) does not list it. | Add the request identifier to the request log middleware and say the error handler reads it from there. | New |
| R-06 | Minor | aidlc/spaces/default/intents/261218-crm-sales-followups/construction/u1-foundation-access/nfr-requirements/traceability.json > upstream_ids and coverage (lines 35-45 and 199-252) | The mapping is applied differently between the stages. The requirement documents and nfr-design/traceability.json use NFRx.1 sub-IDs (NFR1.1 to NFR11.1). The nfr-requirements traceability.json still lists the bare NFR1 to NFR11. The design sub-IDs therefore have no matching upstream rows. The design mapping itself is correct and consistent with requirements.md "Compatibility sub-IDs" (NFR2.1 to security, NFR3.1 to security, NFR5.1 to reliability, NFR6.1 and NFR10.1 to observability, NFR9.1 to performance, NFR11.1 to security). | Update nfr-requirements/traceability.json to the NFRx.1 sub-IDs, the same mapping the design file uses. This is an identifier change only. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| Manual cross-check of R, S, O, P and SC rows against nfr-requirements files | All requirement rows have a design row. O1.2 does not exist in the requirement or the design (numbering gap only). | Coverage is complete. The numbering gap needs no action. |
| Manual check of the NFR sub-ID mapping in nfr-design/traceability.json | Consistent with requirements.md lines 130-142. N/A rows are justified. | Mapping applied correctly in the design. |

### Summary

Every U1 requirement has a design element, and the design adds no scope beyond U1. It is consistent with C6 and C9 and with the NFR1.1 to NFR11.1 mapping. Two Major gaps should be fixed at the gate: the R1.3 seed rule contradicts BR1.12, and the CSRF and 401 interaction is left unspecified. This stays within the READY limit of two Major findings.

READY
