## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-18T00:00:00Z
**Iteration:** 2
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Minor | app/interviews/services.py > cancel_scheduled (log_event call inside the loop) | The "interview.cancel ok" log line for each pipeline cancellation is written inside the move's transaction. If a later step of the move fails and the move rolls back, the log still says the interview was cancelled while the database still has it Scheduled. | Log after the move commits (or log the count once from the pipeline after commit), or word the line so it does not claim a result before the commit. | Resolved (reviewer) |
| R-02 | Minor | app/static/js/dialogs.js, app/static/js/interview-slot.js, app/static/js/staff-list.js, app/templates/partials/list_status.html, app/templates/partials/pager.html, app/templates/partials/staff_table.html, app/templates/recruiter/applicants_table.html; code-generation-plan.md > Summary and Assumptions | The plan names only interviews-panel.js, my-interviews.js and applicants-panel.js, and says the Unit adds one unrequested element (the index). The build also adds three shared scripts and four shared templates, and moves the U4 Applicants table into a partial. code-summary.md describes them, but the approved plan does not. | Record these shared files and the Applicants table refactor in the plan's Assumptions, or note at the gate that the person accepts them as a de-duplication needed by the lint duplication limit. | Resolved (reviewer) |
| R-03 | Minor | app/interviews/tests/test_us5_concurrency.py > test_nfr7_14_a_move_and_a_reschedule_at_the_same_moment_both_finish_without_deadlock | The test shows no deadlock only by chance of timing: both orders pass, so a reversed lock order could still pass on a lucky run. The application-first order is proved separately by the 5 s `try_again` test, but only for reschedule. | Add the same held-application-lock check for cancel, so the order is proved for every write that takes both locks. | Resolved (reviewer) |
| R-04 | Minor | app/interviews/services.py > _hold_slot_keys and the module docstring | The lock order written in the docstrings (job, application, interview and offer rows) does not mention the advisory keys, which now sit between the application row and the interview rows. The order is sound today, but a later writer could take a key before the application row without any text warning them. | Add one line to the lock-order docstring: job, application, advisory keys (sorted), interview and offer rows. | New |
| R-05 | Minor | app/interviews/tests/test_us5_concurrency.py > concurrency tests | No test pins that a wait on an advisory key answers 409 try_again. I confirmed it by hand, but nothing in the suite does. | Optionally add a test that holds the interviewer advisory key on a second connection for more than 5 s and expects 409 try_again from schedule. | New |

> R-01 Reviewer note: cancel_scheduled now logs its interview.cancel ok line through transaction.on_commit, and the new rollback test passes.

> R-02 Reviewer note: The plan Assumptions now list the shared scripts and partials and the removal of created_by.

> R-03 Reviewer note: The new test for a cancel that waits more than 5 s for the application row exists and passes, so the application-then-interview order is proven for cancel.

### Validation Tool Results

| Tool | Result | Interpretation |
| --- | --- | --- |
| pytest app/interviews app/applications | 598 passed | No regression. |
| ac5_2_6 race test run 20 times | 20 of 20 passed | The advisory locks fix the deadlock that gave try_again instead of the clash code. |
| Hand check of an advisory lock against lock_timeout | SQLSTATE 55P03 after 1.0 s | A long advisory wait answers 409 try_again. |

### Lock-order analysis

Every write takes locks in this order: job (pipeline only), application row, advisory keys (schedule and reschedule only), interview rows.

- Cancel and the pipeline move take no advisory key. Complete locks only the interview row. None of them can form a cycle with the others.
- A pipeline move and a schedule or reschedule on the same application are serialised by the application row.
- A move on application A against a schedule on application B for the same interviewer: B may wait on A's uncommitted cancellation, but A needs nothing B holds, so there is no cycle.
- Two reschedules on different applications that share an interviewer queue on the same key. Each takes at most two keys in sorted order, so the sorted order is enough.
- Reschedule locks only the new interviewer's key, which is correct because the old booking is the same row.
- hashtext is a 32-bit hash, so two keys can collide. That adds an extra wait, and at worst a deadlock that ends as 409 try_again. The risk is negligible here.
- The advisory wait honours lock_timeout. I checked it by hand: with lock_timeout set to 1s, the second connection failed after 1.0 s with SQLSTATE 55P03, which is in LOCK_FAILURE_STATES, so locked() answers 409 try_again. SET LOCAL lock_timeout runs before _hold_slot_keys, so it covers these waits.

### Summary

The lock order is consistent across schedule, reschedule, cancel, complete and the pipeline move, and the sorted advisory keys cannot form a cycle. The plan adds no scope, the suite shows no regression (598 passed, race test 20 of 20), all three prior findings are fixed, and only two optional Minor notes remain.
