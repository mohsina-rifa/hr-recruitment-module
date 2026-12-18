# Code Summary — u5-interviews

BMAD agent: Dev (James)

## What was built

All 25 plan steps are done. The full file list is in `source-manifest.json` (56 files). `traceability.json` maps every U5 acceptance criterion, business rule and detailed NFR, plus the U4 criteria this Unit's design lists, to their tests. It has 135 ids: 134 are covered, and 1 (AC4.6.6) is marked as U6 work. Every test it names exists in the file it names.

- **Data (`interviews/models.py`, migration `0001_initial`):**
  - `Interview` has these fields:
    - `application` and `interviewer`, both `PROTECT`;
    - `applicant_key` (the application's case-folded email key), `starts_at` and `ends_at`;
    - `status`: scheduled, completed or cancelled;
    - `note` (up to 1,000 characters) and `cancel_reason` (up to 500);
    - `completed_at`, `cancelled_at` and `created_at`.
  - There is no `created_by` field, as decided at plan approval. Who booked an interview is read from the `interview.scheduled` audit entry.
  - The check constraint `ends_after_starts` keeps every end after its start.
  - Two exclusion constraints stop clashes: `no_interviewer_clash` (same interviewer) and `no_applicant_clash` (same `applicant_key`).
    - Each compares half-open `[)` `tstzrange` ranges with `&&`, so back-to-back interviews are allowed.
    - They count only Scheduled and Completed interviews.
    - They use btree_gist from `core.0001_btree_gist`, which the migration depends on.
  - The index `interview_status_start` is on (status, starts_at).
- **Rules (`interviews/rules.py`, no database):**
  - Every message the API shows.
  - `weekend_field(start, end)` checks for a Dhaka Friday or Saturday. A weekend start names `starts_at`; a weekday start that runs into the weekend names `ends_at`. It is built on `core.time.touches_weekend`, which leaves out the end itself.
  - `clean_text` composes text to NFC and trims it.
  - The list-order expressions put Scheduled interviews first, soonest first. Completed and Cancelled follow, newest first, and the id breaks ties.
- **Selectors:**
  - `recruiter_list(filters)` and `mine(interviewer)`. Both use `select_related` and the shared order.
  - `get_mine` answers 404 for another interviewer's interview.
  - `interviewers()` lists the active interviewers by name.
  - `scheduled_for_update` and `get_for_update` take the row locks.
  - The real `has_completed_interview` is true when any Completed interview exists.
- **Service (`InterviewService`):**
  - `schedule`, `reschedule`, `cancel` and `complete` check their fields before any lock. Then, inside `locked()` (5 s lock timeout), they lock the application row and then the interview row. This is the C9 order the pipeline also uses.
  - After the locks come the status and step checks, then the write and `audit.record` in the same transaction.
  - `complete` locks only the interview and refuses before `ends_at`.
  - The constraints decide clashes; nothing is read first to look for one. A constraint error becomes 409 `interviewer_clash` or `applicant_clash`.
  - Each call writes one `interview.<action>` log line, holding ids and the result only.
  - The real `cancel_scheduled(application_id, actor, now)` cancels every Scheduled interview of the applicant inside the move's transaction. It audits each with `by_pipeline: true` and leaves Completed interviews alone.
- **API (`interviews/api.py`, `interviews/serializers.py`, `config/urls.py`):**
  - `GET` and `POST /api/v1/interviews`;
  - `PATCH /api/v1/interviews/{id}` (DELETE answers 405);
  - `POST /api/v1/interviews/{id}/cancel`;
  - `GET /api/v1/users?role=interviewer` (id and name only);
  - `GET /api/v1/my/interviews` and `GET /api/v1/my/interviews/{id}`;
  - `POST /api/v1/my/interviews/{id}/complete`.

  Access and other behaviour:

  - The recruiter views check the role before CSRF. Complete checks 401, then 403, then `csrf_failed`, in that order.
  - Every 401, 403 and `csrf_failed` is logged under the service's event.
  - Times must carry an offset and are answered in UTC with a `Z`.
  - `openapi.yaml` was regenerated, and `make openapi` passes with `--validate --fail-on-warn`.
- **Pages:**
  - `/recruiter/interviews` (`recruiter/interviews.html`) has the status and interviewer filters, the table, paging, and the Reschedule and Cancel dialogs.
  - `/my/interviews` is now `interviews.views.my_interviews_page`, which replaces U1's placeholder in `accounts/views.py`. It shows the interviewer's own interviews and the Complete dialog with a required note.
  - The recruiter header links to Interviews.
  - Applicants at Interview get a **Schedule interview** button and dialog on the Applicants page, with a success notice.
  - Every value is shown through autoescaping or `x-text`. No `safe` filter and no `x-html` is used anywhere.
- **Scripts:**
  - `interviews-panel.js` and `my-interviews.js` are the two interview lists.
  - Shared parts:
    - `interview-slot.js`: Dhaka inputs to `+06:00` instants, slot messages, and the interviewer list fetched when a dialog opens;
    - `dialogs.js`: open, close and focus, plus `submitField` for one-field dialogs;
    - `staff-list.js`: `compose`, `buildQuery`, `listView`, `pageNavigation` and `fetchPage`.
  - `applicants-panel.js` now uses these shared parts and gained the Schedule dialog.
- **Seed (`interviews/seed.py`, called from the seed command after `seed_pipeline`):**
  - Arif, the seed applicant at Interview, gets two interviews, both booked through `InterviewService`:
    - one Scheduled with Farhana on the next working day, 10:00 to 11:00 Dhaka;
    - one Completed with Rakib on the previous working day, completed with an invented note.
  - It adds nothing when any interview exists.
  - The message is now "Seed done: … applications, N pipeline moves and N interviews added."
- **Deferred criteria closed here:** AC4.3.6, AC4.4.2 and AC4.6.5 now pass against the real interview checks (`test_us5_6_pipeline.py`).

## Test results (final run)

| Command | Result |
|---|---|
| `make lint` | exit 0. Ruff (with C90 max complexity 15): all checks passed. ruff format: clean. djLint lint and check: 0 errors. ESLint: clean, 0 warnings. jscpd: **0 clones** (0.00 %). |
| `make audit` | exit 0. pip-audit: no known vulnerabilities. npm audit (web and e2e): 0 vulnerabilities. |
| `make test` | exit 0. pytest: **904 passed**, API line coverage **99.49 %** (floor 80 %). Vitest: **123 passed** in 7 files, web line coverage **95.26 %** (floor 65 %; statements 94.47 %). Playwright: **64 passed** (32 tests × desktop and phone). |

Before this Unit: pytest 716, Vitest 83, Playwright 52.

New U5 tests:

- **pytest (188):**
  - 137 scenario tests in `test_us5_1_schedule.py` … `test_us5_6_pipeline.py` and `test_us5_concurrency.py`;
  - 26 unit tests in `unit/test_rules.py`, which need no database;
  - 20 service tests in `test_service.py`;
  - 5 seed tests in `test_seed.py`.
- **Vitest (40):**
  - 25 in `interviews-panel.test.js`;
  - 9 in `my-interviews.test.js`;
  - 6 Schedule dialog cases added to `applicants-panel.test.js`.

  Shared data is in `interview-fixtures.js`. Line coverage: `interviews-panel.js` 95.6 %, `my-interviews.js` 97.5 %, `interview-slot.js` 96.15 %, `staff-list.js` 97.14 %, `applicants-panel.js` 99.4 %.
- **Playwright:** 6 tests in `interviews.spec.ts`, each run on desktop and phone.

The tests cover each area the person asked to have checked:

| Area | Tests |
|---|---|
| Interviewer and applicant clashes | AC5.2.2, AC5.2.3, AC5.2.4 (another job, email in a different case), surrounding and inside bookings, Completed keeps its slot, AC5.4.2 and AC5.4.5 on reschedule |
| A real two-thread booking race, exactly one success | AC5.2.6 (`transaction=True`, two threads and connections behind a barrier, parametrized over an interviewer clash and an applicant clash) |
| Back-to-back allowed | AC5.2.1 and AC5.4.3 (a reschedule ignores its own old slot) |
| Friday and Saturday refused in Dhaka time | AC5.3.1–AC5.3.7, the midnight Dhaka boundaries on both sides, and in the unit tests Thursday 23:00 → Friday 00:00 accepted, one minute more refused, and Friday and Sunday 00:00 Dhaka checked against their UTC instants |
| Reschedule and cancel | AC5.4.1–AC5.4.10, partial PATCH merging, an empty PATCH, a reschedule after the applicant left Interview, and no audit on failure |
| Mandatory completion note | AC5.5.5 (1,000 accepted, 1,001 refused), BR4.3 (empty, spaces-only, null and missing), and in the browser before sending |
| Role-based access | 401 on every interview endpoint, 403 for the wrong role, 404 for another interviewer's interview, and the order 401 → 403 → `csrf_failed` on complete |
| Pipeline cancels interviews when the applicant leaves Interview | AC5.6.3–AC5.6.6, other moves leave interviews alone, a failing audit inside `cancel_scheduled` rolls the whole move back, and the move-plus-reschedule race with no deadlock |
| AC4.3.6, AC4.4.2, AC4.6.5 | passing for real in `test_us5_6_pipeline.py` |

## Test-first evidence

The custom posture orders the AC-named scenario tests first. Before any implementation code existed, I wrote and ran them:

- **pytest `app/interviews`:** **97 failed, 37 errors, 3 passed** out of 137. The failures were 404 responses for the missing addresses, and the errors were an `ImportError` for `interviews.models`. The 3 that passed test behaviour that already existed:
  - AC5.5.7: U4's move API already refuses an interviewer with 403;
  - the My interviews redirect;
  - the heading and sign-out link from U1's placeholder page.
- **Playwright `interviews.spec.ts`:** **12 failed out of 12** (6 tests × 2 projects).
- **Baseline before any edit:** pytest 716 passed.

After the implementation, `app/interviews` gave 137 passed. The unit, service and seed tests and the Vitest tests were written after the code, as the posture orders.

The first full Playwright run had 3 of 12 interview tests failing. The cause was the test set-up, not the product. `workingDay()` moves a Friday or Saturday forward to Sunday, so two tests could land on the same date and book Farhana at the same hour in the one shared database. Each test now books its own hours, and all 12 pass.

## Earlier tests changed, with reasons

1. **`app/applications/tests/test_pipeline_service.py`:**
   - `test_br5_1_the_temporary_checks_answer_false_and_zero_until_u5_and_u6` became `test_br5_1_the_temporary_offer_checks_answer_false_until_u6`. The interview checks are real now and need the database; they are tested in `app/interviews/tests`. The offer stubs are still checked.
   - Its private `_lines` log helper moved to `core/tests/support.py` as `log_lines`, shared with the U5 service tests. This avoids a jscpd clone.
2. **`app/applications/tests/test_us4_8_concurrency.py`:** its private `_send_together` moved to `core/tests/support.py` as `send_together`, shared with the U5 race tests. Behaviour is unchanged.
3. **`e2e/tests/pipeline.spec.ts` and `e2e/tests/helpers.ts`:** `newApplicant` (which now also returns the application id), `CV_NAME`, the open seed job name and the PDF fixture moved to `helpers.ts` (which also gained `SEED_INTERVIEWER`), so `interviews.spec.ts` uses the same helper. The U4 tests are unchanged and pass.
4. **`web/tests/applicants-panel.test.js`:** the Schedule dialog cases were added. No existing case changed.

No earlier test expected Interview → Offer to answer 409 when a Completed interview was present, so no other test needed changing.

## Deviations, with reasons

1. **Fixtures are in `app/interviews/tests/conftest.py`.** The plan put the shared helpers in `support.py`. The pytest fixtures (`second_interviewer`, the CSRF clients, `open_job`, `at_interview` and `clock`) live in `conftest.py`, and `support.py` keeps the plain helpers.
2. **New shared front-end modules and template partials:**
   - Modules: `dialogs.js`, `interview-slot.js` and `staff-list.js`.
   - Partials: `interviews/slot_fields.html`, `interviews/table.html`, `partials/pager.html`, `partials/list_status.html`, `partials/staff_table.html` and `recruiter/applicants_table.html`.
   - Without them, jscpd found 21 clones (markup 8.53 %). They are now at 0.
   - U4's `applicants-panel.js` uses `compose`, `buildQuery`, `fetchPage` and `dhakaDayTime`. Its own Dhaka formatter and list getters were removed, with behaviour unchanged.
   - U4's `applicants.html` uses the partials and gained the Schedule button, the notice and the dialog.
   - The slot helpers live in their own module so that `applicants-panel.js` and `interviews-panel.js` do not import each other.
3. **My interviews loads the list from the API when the page opens.** This way AC5.5.12's load error can show; with the server-rendered list alone it could not.
4. **The interviewer list answers `{"results": [...]}`** with id and name only, like the other lists. A missing `role` is refused 422, like an unknown one.
5. **An inactive user with the interviewer role is refused** like a non-interviewer (BR1.3).
6. **`InterviewService.reschedule` takes no `now`.** No reschedule rule depends on the clock.
7. **The seed message test is new.** No existing test checked the seed message, so step 21's "extend the existing test" became `test_the_seed_message_names_the_interview_count`.
8. **The interview migration's import order** was set by hand to Ruff's order, with `interviews.models` as a first-party import, after `makemigrations` wrote it.
9. **`test_service.py` also covers:** the exact answer fields, the database index and constraints read through introspection, the pipeline's cancel log line, and `result_of` for an unknown error.
10. **Interviews in the e2e tests book their own hours** (see Test-first evidence).

No acceptance criterion, business rule or scope changed.

## Changes after the code review (review-01, READY with three Minor findings)

1. `cancel_scheduled` now writes its `interview.cancel ok` log line through `transaction.on_commit`, so a move that rolls back leaves no false log line. New test: `test_br5_2_a_rolled_back_move_writes_no_interview_cancel_ok_log_line`.
2. The shared scripts and partials (deviation 2) are now also listed under Assumptions in the plan.
3. New test `test_nfr7_14_a_cancel_waiting_over_5_seconds_for_the_application_answers_409_try_again` proves that cancel, like reschedule, takes the application lock first.
4. **The booking race found during checkpoint verification.** `make test` once failed `test_ac5_2_6_..._exactly_one_succeeds[interviewer_clash]`: the losing booking got 409 `try_again` instead of `interviewer_clash`. Two clashing INSERTs into a GiST exclusion constraint can each wait for the other's uncommitted row, and PostgreSQL ends one as a deadlock. Schedule and reschedule now take transaction-level advisory locks on the interviewer and the applicant key (`_hold_slot_keys`), in sorted order after the application lock. Clashing bookings now queue, and the second one gets the clash code. The constraints are still the source of truth. The test then passed 40 runs out of 40.

## Changes after the re-review (review-02, READY with two Minor findings)

1. The documented lock order in `core/locking.py` and `interviews/services.py` now includes the step "advisory keys (sorted)" between the application row and the interview rows.
2. New test `test_nfr7_14_a_booking_waiting_over_5_seconds_for_an_interviewer_key_answers_409_try_again` proves that a wait over 5 s on an advisory key answers 409 `try_again` and writes nothing.
