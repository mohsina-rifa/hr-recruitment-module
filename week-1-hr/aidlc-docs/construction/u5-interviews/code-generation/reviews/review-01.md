## Review

**Verdict:** READY
**Reviewer:** aidlc-architecture-reviewer-agent
**Date:** 2026-12-18
**Iteration:** 1
**Verdict Dictated:** no

### Findings

| ID | Severity | Location | Finding | Required action | Status |
|---|---|---|---|---|---|
| R-01 | Minor | app/interviews/services.py > cancel_scheduled (log_event call inside the loop) | The "interview.cancel ok" log line for each pipeline cancellation is written inside the move's transaction. If a later step of the move fails and the move rolls back, the log still says the interview was cancelled while the database still has it Scheduled. | Log after the move commits (or log the count once from the pipeline after commit), or word the line so it does not claim a result before the commit. | New |
| R-02 | Minor | app/static/js/dialogs.js, app/static/js/interview-slot.js, app/static/js/staff-list.js, app/templates/partials/list_status.html, app/templates/partials/pager.html, app/templates/partials/staff_table.html, app/templates/recruiter/applicants_table.html; code-generation-plan.md > Summary and Assumptions | The plan names only interviews-panel.js, my-interviews.js and applicants-panel.js, and says the Unit adds one unrequested element (the index). The build also adds three shared scripts and four shared templates, and moves the U4 Applicants table into a partial. code-summary.md describes them, but the approved plan does not. | Record these shared files and the Applicants table refactor in the plan's Assumptions, or note at the gate that the person accepts them as a de-duplication needed by the lint duplication limit. | New |
| R-03 | Minor | app/interviews/tests/test_us5_concurrency.py > test_nfr7_14_a_move_and_a_reschedule_at_the_same_moment_both_finish_without_deadlock | The test shows no deadlock only by chance of timing: both orders pass, so a reversed lock order could still pass on a lucky run. The application-first order is proved separately by the 5 s `try_again` test, but only for reschedule. | Add the same held-application-lock check for cancel, so the order is proved for every write that takes both locks. | New |

### Validation Tool Results

| Tool | Result | Interpretation |
|---|---|---|
| python -m pytest interviews --no-cov (run from app/) | 188 passed | The Unit's own suite is green. I did not re-run the full make lint, make audit or make test; the reported 904 / 123 / 64 are taken from the developer's report. |
| grep for x-html, safe filter, innerHTML, mark_safe in templates, scripts and interview code | no hits | Meets NFR5.28 (x-text only, no safe). |

### Verified against the plan

- **Interview model:** no `created_by`, as decided at plan approval. It has PROTECT keys, the `ends_after_starts` check, the two exclusion constraints on half-open `[)` ranges conditioned on Scheduled and Completed, and the `(status, starts_at)` index. The migration depends on `core.0001_btree_gist` and matches the model.
- **Clash handling:** the service reads nothing before the insert. The constraint error maps to 409 `interviewer_clash` or `applicant_clash`. The back-to-back, surrounding, contained, cross-job, case-folded, cancelled-frees-slot and Completed-keeps-slot tests are real. The two-thread race uses two real connections and `transaction=True`, and asserts one 201, one 409, one row and one audit entry.
- **Lock order:** schedule, reschedule and cancel take the application row (`get_for_update`) and then the interview row inside `locked()` (5 s timeout). `complete` locks only the interview. `cancel_scheduled` locks interviews in id order under the pipeline's application lock. A test that holds the application lock and expects `try_again` with nothing changed proves application-first.
- **Friday and Saturday in Dhaka:** `weekend_field` names `starts_at` for a weekend start and `ends_at` for a weekday start that runs in. The end is excluded, so Thursday 23:00 to Friday 00:00 is accepted. Tests cover Saturday 23:00 Dhaka (17:00 UTC), the UTC edges, and BR1.4 before BR1.5.
- **Role then CSRF:** the recruiter writes use `RoleBeforeCsrf`. `complete` uses `csrf_after_role` with `[IsInterviewer, CsrfChecked]`. Refusals are logged. Tests assert the order 401, 403, `csrf_failed`.
- **Required note:** missing, null, empty and spaces-only are refused (422). The limit is 1,000 characters after NFC and trim. Completing before `ends_at` is a 409. The note is kept out of the audit entry.
- **Automatic cancellation:** `_run_side_effects` calls `cancel_scheduled` inside the move's transaction when leaving Interview. `test_br5_2_a_failing_audit_...rolls_the_whole_move_back` shows the step, version, pipeline event, interview status and audit rows all unchanged.
- **Carried criteria:** AC4.3.6, AC4.4.2 and AC4.6.5 exercise the real interview gate through U4's move API. AC4.6.5 also checks that the refused move leaves the Scheduled interview alone.
- **No personal data in logs:** the log carries interview, application and actor ids plus a result only. `__str__` uses the id. A test checks that names, emails, notes and reasons are absent.
- **Scope creep:** only the three Minor points above. Existing-test edits are limited to the U4 stub tests (plan step 23).

### Summary

The Unit builds the approved plan. It satisfies BR1–BR6 and the named NFRs, and the AC-named tests use the real constraints, real threads and the real pipeline path. Three Minor points remain: one log line written before commit, unplanned shared files, and a lock-order test that proves less than it appears to. None blocks.
