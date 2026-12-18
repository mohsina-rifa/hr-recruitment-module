## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-15
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/functional-design/functional-spec.md > W1 step 3 (natural key: user email, job title and department) and rules.md > BR1.2 | AC1.1.3 has a recruiter edit a seeded job, then restart, and expects the edit kept and nothing added. If the seed finds a job by title and department and the recruiter edits the title or department (AC1.4.8 allows a title edit), the seed no longer finds it and creates a duplicate. The natural key does not survive the edit the criterion describes. | Give seeded jobs a key the recruiter cannot edit (for example a stable seed key kept on the record, or a seed-owned marker), and state it in BR1.2 and in entities.md. Add an edge case to BR1.2: edit the key fields, restart, nothing is added. | New |
| R-02 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/functional-design/rules.md > BR6.2 | BR6.2 says the counts are 0 and that u4 and u6 replace them. It leaves out what unit-of-work.md requires: `hired_count` lives in the Applications area's selectors and `reserved_count` in the Offers area's selectors, a comment names the replacing Unit, and a unit test checks both return 0 and that Jobs calls them. | Add the owning areas, the replacing-Unit comment and the unit test to BR6.2 or BR4.7, so Code Generation has no gap. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/functional-design/rules.md > BR4.2 | The Job entity sets salary_min and salary_max to at least 0 and every field as required, but BR4.2 lists neither a negative-salary nor a missing-field refusal. | Add negative salary and missing required fields (422 validation_error naming the field) to BR4.2. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/functional-design/rules.md > BR1.2 trigger "every start" | The SRS entrypoint runs the seed only when `SEED_ON_START=true`. BR1.2 says it runs on every start. | Say the seed runs when the seed switch is on, and is safe to run any number of times. | New |
| R-05 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/functional-design/rules.md > BR1.3, BR2.6 | The rules name pytest, Vitest, Playwright and Django's hasher. This is more technology than a functional design needs. The SRS already pins these. | Optional: state the behaviour (coverage floors, slow adaptive hash) and leave tool names to the SRS. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| Manual cross-check of traceability.json | All 42 AC1.x.y ids (US1.1 to US1.5) present, each with a BR target that exists in rules.md | Mapping is correct. AC1.4.13 and AC1.5.5 map to BR3.3, AC1.4.14 and AC1.4.15 to BR4.5. The reverse list covers BR4.7, BR5.4 and BR6.1 to BR6.3 with reasons. |
| Manual SRS check | Error codes (401 not_authenticated, 403 forbidden and csrf_failed, 409 conflict, 422 validation_error, 503 unavailable, 500 server_error with request id), field limits, 20/100 paging, the cutoff at 18:00 UTC, and one time helper in core/time.py all agree | The deadline rule takes `now` explicitly (BR5.1, BR5.2, BR6.1). R-07 seed imports sit inside the command and the seed is in the import-cycle test (BR1.2, BR6.3). |
| Deferred criteria check | AC1.1.1, AC1.1.2, AC1.4.7 and AC1.5.1 each map to a BR, with a named later test (U2 or U6) and an interim U1 test | This matches unit-of-work.md and the Deferred Test Dependencies table. |

### Summary

The design covers all 42 criteria of US1.1 to US1.5 with correct mappings and agrees with the SRS and unit-of-work.md. It adds no scope, and the four deferred criteria are handled as specified. The one Major finding is the seed's natural key, which an edit allowed by AC1.4.8 can break and so violate AC1.3 idempotency (AC1.1.3). It should be fixed, but a single Major does not block, so the design is READY.
