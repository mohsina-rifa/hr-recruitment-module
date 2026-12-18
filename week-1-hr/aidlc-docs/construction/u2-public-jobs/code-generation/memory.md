<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->
- 2026-12-17T04:20:00Z — test-first evidence (acceptance red): the five AC-named pytest files for US2.1–US2.5 (plus carried AC1.1.1, AC1.4.7, AC1.5.1) were written before any U2 code and run with `python -m pytest app/jobs/tests/test_us2_*.py --no-cov`: 83 failed, 0 passed (no `/` route, no public API, no close/reopen, no `job_is_open`). The two new Playwright specs (`e2e/tests/public-jobs.spec.ts`, `e2e/tests/close-reopen.spec.ts`) were run the same way before the code: 14 failed (7 tests × desktop and phone).
- 2026-12-17T04:37:00Z — acceptance green: after steps 7–14 the same 83 scenario tests passed.
- 2026-12-17T04:30:00Z — BR5.5 order (401, 403 role, 403 csrf_failed) needs the CSRF check after the role check; DRF's session authentication checks CSRF while signing in. Added a `RoleBeforeCsrf` view mixin in `core/auth.py` (`csrf_after_role` flag read by `SessionAuth.enforce_csrf`, plus a `CsrfChecked` permission placed after `IsRecruiter`). A separate authentication subclass was tried first and dropped because drf-spectacular refused two "session" components.
- 2026-12-17T04:30:00Z — `core.locking.locked()` takes no job id in U1; the services lock the job row with U1's `_lock_job` inside `locked()`, as publish does.
- 2026-12-17T04:30:00Z — reopen with an invalid body: the view calls `services.check_reopenable` (lock, 404, 409) before raising the 422, so BR5.5's order holds for bad input too.
- 2026-12-17T04:36:00Z — AC2.5.6 "who and when": the audit entry's time comes from the Audit area's own default clock (U1 `AuditEntry.created_at`), not the request's `now`; the scenario test was corrected to check the time lies within the request instead of equalling the frozen clock. The C3 `record()` contract was left unchanged.
- 2026-12-17T04:30:00Z — the apply form itself belongs to u3-apply; the open job page shows the apply section (`data-testid="job-apply-section"`) that U3 fills, and it is absent when the job is not open.

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->
- 2026-12-17T04:50:00Z — `test_br6_1_seed_adds_a_job_closed_by_hand_and_one_past_its_deadline` (a scenario-level test in `test_us2_1_browse.py`) was written after the seed code, not before it; recorded as a deviation in code-summary.md.
- 2026-12-17T04:50:00Z — files outside the plan's Touches list were changed: `core/auth.py` (`RoleBeforeCsrf`, needed for BR5.5 order), `templates/partials/field.html` (id prefix and error set for the reopen form), `jobs/tests/factories.py` (`make_published_job`), and U1's `e2e/tests/create-publish.spec.ts` plus `e2e/tests/helpers.ts` (shared `createDraftJob`, which removed a jscpd clone). U1's behaviour and tests are unchanged.
- 2026-12-17T04:50:00Z — process slip: the close/reopen concurrency test was appended to `test_concurrency.py` once through a shell heredoc instead of the file tools, and two scratch files were written under `build/` (since deleted).
- 2026-12-17T04:52:00Z — the AC2.1.6 Playwright test first checked every card's title with `toBeInViewport({ ratio: 1 })` without scrolling, so it failed once more jobs than fit on one 800 px screen existed; the test now scrolls each card into view first, so it still measures width at 360 px. The check itself was not weakened.

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->
- 2026-12-17T04:45:00Z — kept U1's `job_public_list` index beside the new `job_open_filter (status, deadline, published_at)` index rather than dropping it; removing a U1 index is outside this plan.
- 2026-12-17T04:45:00Z — extracted `public/job_facts.html` and shared by list and job page to keep jscpd at 0 clones; the job page labels the date "Deadline" (not "Apply by") so a closed job's page never shows the word "Apply".
- 2026-12-17T04:45:00Z — Context7 could not be used (invalid API key); the django-filter 26.2 API was checked in the installed package sources instead.

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
