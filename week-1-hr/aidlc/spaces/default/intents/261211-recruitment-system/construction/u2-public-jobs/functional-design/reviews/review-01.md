## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-17
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Major | aidlc/spaces/default/intents/261211-recruitment-system/construction/u2-public-jobs/functional-design/rules.md > BR5.2 and BR1.2 | BR5.2 defines "closed" as status closed or published past the cutoff, and answers 409 for an open job. A job that is published, before its deadline, and full (hired >= openings) is neither: it reads as closed with reason `full` (BR1.2) but is not reopenable under BR5.2. AC2.5.3 (1 opening, 1 hired, reopen gives 422 `openings`) and the requirement that auto-close happens when full are therefore not decided for this state: the rule can give 409 or 422 depending on a reading. Nothing says whether hiring writes status closed. | State the reopen precondition as "not open" (status closed, past the cutoff, or full), so a full job reaches the BR5.4 check and gets 422 `openings`. Or record that the hire closes the job in U6 and say what status the job holds. | New |
| R-02 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u2-public-jobs/functional-design/rules.md > BR5.1, BR5.2 and functional-spec.md > W5, W6 | Close and reopen do not say what happens for an unknown job id (404 in the contract's status codes), or for a missing CSRF token on these session-authenticated POSTs (403). Check order (401, 403, 404, 409, 422) is also not stated. | Add 404 and 403-CSRF to BR5.5 or the workflows and fix the check order. | New |
| R-03 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u2-public-jobs/functional-design/rules.md > BR2.1 and BR5.2 | Reopen leaves `published_at` unspecified. The default sort key is `published_at`, so a reopened job either keeps its old position or jumps to the top, and the audit entry does not record which. | Say that reopen keeps `published_at` (or resets it) and test the chosen order. | New |
| R-04 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u2-public-jobs/functional-design/functional-spec.md > W1 step 3-4 | The open filter is applied per job from `hired_count(job_id)` after reading published jobs, then paged with a total count. Written this way it is a per-job call and a Python-side filter, so the total and the page cannot come from one database query. This is harmless while the count is 0 but becomes a cost problem once U4 replaces it. | Either note that the list uses a set-based hired count (one grouped query) or accept the per-job cost explicitly for this scale. | New |
| R-05 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u2-public-jobs/entities.md > PublicJobSearch department, location and frontend-components.md > JobSearchForm | The drop-down values (distinct departments and locations among open jobs) have no source in the contract: `GET /api/v1/public/jobs` is listed with no facet field, and the rule does not say whether the server-rendered page reads them directly. | State that the page reads them from a Jobs selector rather than the API, or add them to the list answer in the contract. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| traceability, upstream-coverage, required-sections sensors | PASS (reported by the dispatch) | Not re-run. I checked by hand that every US2.1 to US2.5 criterion appears in traceability.json. |
| Manual check: cutoff | PASS | BR1.1 uses now < 18:00 UTC on D, which matches AC2.4.1 to AC2.4.3 and SRS section on derived is_open. |
| Manual check: reopen openings rule | PASS with the Major above | BR5.4 (n <= hired or n < hired + reserved gives 422) matches the SRS capacity rule and FR1.5. |
| Manual check: deferred ACs | PASS | AC2.3.5 and AC2.5.3 go to U6, AC2.4.5 to U4, AC1.1.1, AC1.4.7 and AC1.5.1 are closed in U2, all matching unit-of-work.md and its deferred-dependencies table. |
| Manual check: contract | PASS | Endpoints /public/jobs, /public/jobs/{id}, close and reopen, and the 401/403/404/409/422 codes follow contract-summary.md. No scope creep found (single sort order, no extra entities). |

### Summary

The design is sound and implementable: the is-open cutoff, search and filters, deferred-AC handoffs and contract codes all line up. The one real gap is the reopen precondition for a published, full job, which leaves AC2.5.3 ambiguous between 409 and 422. The rest are minor clarifications.
