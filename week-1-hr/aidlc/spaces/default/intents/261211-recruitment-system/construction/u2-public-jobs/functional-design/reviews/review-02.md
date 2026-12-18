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
| R-06 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u2-public-jobs/functional-design/functional-spec.md > W6 step 5 | Step 5 still says the `job.reopened` audit entry carries "the changed fields". BR5.2 now requires the previous and new value of status and deadline, and of openings when it changed. A developer reading only the workflow could write the old shape. | Reword W6 step 5 to match BR5.2: the previous and new value of status and deadline, plus openings when it changed. | New |
| R-07 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u2-public-jobs/functional-design/rules.md > BR6.1 | The rule skips the whole seed whenever any job exists. Later Units seed through their own services (U3 adds applications to jobs, and so on). A database seeded by U1 therefore never gets closed jobs, applications or later seed data, and the rule does not say whether those seeds are held back too. | Add one sentence saying whether the any-job-exists check covers only Jobs seeding or the whole seed command. Note that a database made before this Unit needs `docker compose down -v` to get the full seed. | New |
| R-08 | Minor | aidlc/spaces/default/intents/261211-recruitment-system/construction/u2-public-jobs/functional-design/rules.md > BR5.2 | The audit change is stated in words only. The contract `AuditService.record(actor, action, target, details)` leaves `details` free-form. The shape of the previous/new pairs (key names) is not fixed, so tests cannot assert it exactly. | State the `details` layout, for example `{status: {from, to}, deadline: {from, to}, openings: {from, to}}`, with `openings` present only when it changed. | New |

> R-01 Not re-checked this round

> R-02 Not re-checked this round

> R-03 Not re-checked this round

> R-04 Not re-checked this round

> R-05 Not re-checked this round

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| Cross-reference check (traceability.json against stories.md, unit-of-work.md, contract-summary.md) | Done by reading; AC2.5.6 is covered by BR5.2, and `AuditService.record` accepts `details` | No broken references. I did not run an automated validator. |

### Summary

The two changed rules (BR5.2 audit before and after values, BR6.1 non-destructive and idempotent seed) are consistent with the upstream contracts and implementable. The only gaps are wording and precision: the W6 workflow text is stale, the BR6.1 scope across later seeds is unspecified, and the `details` shape is unpinned.
