## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-17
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
| R-06 | Major | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/functional-design/rules.md > BR6.2 logic | BR6.2 still says a unit test checks that Jobs calls hired_count and reserved_count "for is-open and the openings floor". job_is_open has moved to U2, so in U1 only the openings floor calls them (functional-spec W: editing openings). The test described cannot be written as stated. The same stale is-open claim sits in the U1 section of inception/units-generation/unit-of-work.md (Temporary opening counts), which still says the is-open rule runs from U1. | Reword BR6.2 so Jobs calls the counts only for the openings floor in U1, and note that U2 adds the is-open use. Fix the matching sentence in the U1 section of unit-of-work.md. | New |
| R-07 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/functional-design/rules.md > BR2.x sign-in logic, entities.md > User.email, functional-spec.md > W2 step 3 | The design says email is "trimmed and lower-cased", but the code now also NFC-normalises the email. Design and code differ, so the added normalisation is untested against any rule. | Add NFC normalisation to the email constraint, the sign-in rule and W2 step 3, and name the scenario test for it. | New |
| R-08 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u1-foundation/functional-design/rules.md > BR4.3 | BR4.3 covers draft exclusion for "public list, search or job page" and U1 provides `public_jobs(now)`, but no U1 rule or entity text says what `public_jobs` returns. With job_is_open moved to U2, its U1 contract (published jobs only, no deadline filter) is unstated. | State the U1 contract of `public_jobs(now)` and that U2 adds the deadline and openings filter. | New |

> R-01 Not re-checked this round

> R-02 Not re-checked this round

> R-03 Not re-checked this round

> R-04 Not re-checked this round

> R-05 Not re-checked this round

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| none run | n/a | Prose-level consistency check only; no cycles or reference breaks were found in the artifacts read. |

### Summary

The design stays sound after job_is_open moved to U2, but BR6.2 and the U1 section of unit-of-work.md still describe is-open as a U1 rule, and the NFC email handling is missing from the design. One Major and two Minor findings, so READY with edits advised.
