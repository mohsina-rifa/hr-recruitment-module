# Code Summary — u4-pipeline-screen

BMAD agent: Dev (James)

## What was built

All 28 plan steps are done. The full file list is in `source-manifest.json` (49 files). `traceability.json` maps every U4 acceptance criterion, business rule and detailed NFR to its tests, and the traceability check passes on it with no gaps and no orphans. It has 141 ids: 110 are covered and 31 are marked as later-Unit work.

- **Data (`applications/models.py`, migration `0002_pipeline_event`):**
  - `PipelineEvent` records one row per move: the application and the recruiter (both `PROTECT`), `from_step`, `to_step`, `reason` (up to 500 characters, empty when no reason is given) and `created_at`.
  - The check constraint `pipeline_event_steps_differ` stops a move to the same step from being stored.
  - The index `pipeline_event_history` is on (application, created_at, id).
  - History cannot be changed. `save()` refuses an existing row and `delete()` always refuses. The manager's `update()` and `delete()` raise `AppendOnlyError`.
  - `Application` gets the index `application_step_created` on (step, created_at).
- **Rules (`applications/rules.py`, no database):**
  - The step constants and the move table.
  - `allowed_moves(step, rejected_from)` and `allowed_moves_list` give the moves in the order forward, back, reject, withdraw. Each move has a target, a kind and `reason_required`.
  - Reasons are required for back, withdraw and undo moves.
  - `clean_reason` composes the text to NFC and then trims it. The 500-character limit is counted after cleaning.
- **Service (`applications/services.py`, `PipelineService.move`):**
  - The fields are checked before any lock.
  - Locking uses `locked()` (5 s `lock_timeout`), the job row first and then the application row (C9 order).
  - The checks run in this order: version, then whether the move is allowed, then the required reason, then the gate.
  - A refused move answers 409 with `current_step` and `allowed_moves`.
  - An allowed move updates the step and `rejected_from`, raises the version by one, writes the history entry and the audit entry (steps only), and runs the side effects, all in one transaction.
  - Each outcome is logged with ids, steps and the result only.
  - The gates and side effects call the U5/U6 seams: `interviews.selectors.has_completed_interview`, `interviews.services.cancel_scheduled`, `offers.selectors.has_accepted_offer` and `offers.services.withdraw_open_offer`. These are temporary stubs returning False/0.
- **Selectors:**
  - `hired_count` is now a real count of Hired applicants, and `hired_count_subquery` is a grouped `Coalesce` subquery. This completes AC2.4.5's hired path and BR5.3.
  - `applicant_rows` reads a fixed number of queries whatever the page size.
  - `step_counts` uses one grouped query and fills in zero for every step that has no applicants.
  - `history_for` returns the entries in time order.
  - `job_choices` returns the jobs for the filter.
- **API (`applications/api.py`, `config/urls.py`):**
  - `GET /api/v1/applications` (filters, sort, paging, counts),
  - `GET /api/v1/applications/{id}`,
  - `POST /api/v1/applications/{id}/moves`,
  - `GET /api/v1/applications/{id}/history`,
  - `GET /api/v1/applications/{id}/cv`.
  - Every endpoint is for recruiters only and answers 401, 403 or 404 otherwise. A move without a CSRF token answers 403 `csrf_failed`.
  - The CV is sent as an attachment with the content type of its checked kind, `Cache-Control: private, no-store` and `X-Content-Type-Options: nosniff`. The original name appears only in `Content-Disposition`.
  - `openapi.yaml` was regenerated, and `make openapi` passes with `--fail-on-warn`.
- **Paging (`core/pagination.py`):**
  - `page_errors` names a bad page or page size.
  - `paginate_or_first` falls back to page 1 only when the page is past the end, and never hides a bad value.
- **Screen:**
  - The page is `/recruiter/applicants` (`recruiter/applicants.html`). It shows the counts for each step, a filter form that works without JavaScript, the table, and paging.
  - The Move dialog has a choice of moves, a reason field that shows "(required)" when needed, a character counter, and "Moving…" while the move is sent.
  - The History dialog lists the moves in Dhaka time, with a "Download CV" link and a Move button.
  - The header now links Jobs and Applicants.
  - The Alpine component is in `static/js/applicants-panel.js` (CSP build, text bindings only).
  - Loading, empty, error and sending states are shown.
  - A refused move keeps the dialog open with the message, and on 409 the row is refreshed.
  - Focus returns to the button that opened the dialog.
- **Seed:**
  - A fourth applicant was added.
  - `seed_pipeline` moves the seed applicants through `PipelineService`, so one applicant ends at each of Screening, Interview, Rejected (with a Bangla reason) and Withdrawn.
  - It runs only when no move exists yet.
- **Deferred criteria closed here:**
  - AC2.4.5: moves are allowed on a closed job.
  - AC3.2.2: a rejected applicant cannot apply again.
  - AC3.2.3: a withdrawn applicant cannot apply again.

## Test results (final run)

| Command | Result |
|---|---|
| `make lint` | exit 0. ruff: all checks passed. ruff format: clean. djlint lint and check: 0 errors. ESLint: clean. jscpd: 0 clones (0.00 %, Python included). |
| `make audit` | exit 0. pip-audit: no known vulnerabilities. npm audit (web and e2e): 0 vulnerabilities. |
| `make test` | exit 0. pytest: **711 passed**, API line coverage **99.40 %** (floor 80 %). Vitest: **83 passed** in 5 files, web line coverage **95.2 %** (floor 65 %; statements 93.89 %). Playwright: **52 passed** (26 tests × desktop and phone). |

New U4 tests:

- **pytest:**
  - 197 scenario tests in `test_us4_1_list.py` … `test_us4_9_cv.py`. `test_us4_6_refused.py` holds the full move matrix: every move outside the allowed list answers 409, every allowed move answers 200, and the gates are checked.
  - 41 unit tests in `unit/test_moves.py`, which need no database.
  - 26 service tests in `test_pipeline_service.py`.
  - 3 pipeline seed tests in `test_seed.py`.
- **Vitest:** 26 tests in `applicants-panel.test.js` and 1 GET test in `api.test.js`. `applicants-panel.js` has 98.88 % line coverage.
- **Playwright:** 8 tests in `pipeline.spec.ts`, each run on desktop and phone.

The tests cover each area the person asked to have checked:

| Area | Tests |
|---|---|
| Allowed and forbidden moves | the move matrix |
| Required reasons | AC4.3.2, AC4.4.5, AC4.5.2, plus unit tests |
| Two moves at the same moment | AC4.8.1–AC4.8.3, using two real threads and two connections |
| Stale version | AC4.8.4 |
| Lock timeout answers 409 `try_again` | AC4.8.5 |
| History cannot be changed | AC4.7.3 (405), AC4.7.4 (the model refuses), and deleting the application or the recruiter is refused |
| Counts for each step | AC4.1.2, and the counts follow the job filter only |
| Access by role | 401, 403 and 404 on every address, and CSRF on moves |
| Safe CV download | AC4.9.1–AC4.9.5, a missing file, and read-only access |

## Test-first evidence

Before any implementation code existed, I wrote the scenario tests and ran them:

- **pytest:** all 196 new scenario tests failed (**196 failed, 0 passed**). The failures were 404 responses for the missing addresses and an `ImportError` for `PipelineEvent`.
- **Playwright:** `pipeline.spec.ts` failed in **all 16 runs** (8 tests × 2 projects).

The baseline before any edit was 139 passed for `app/applications` plus the import-cycle test.

After the implementation, I added one more scenario test: the check that a Bangla name is shown on the recruiter page. That brought the scenario count to 197. The unit and service tests were written after the code, as the custom posture orders.

After the implementation, the first Playwright run had 6 passed and 10 failed. The causes were locator problems in the spec, not product faults:

- the reason field was found by its label's raw text instead of by role;
- the page heading matched "Applicants per step" too.

The full run then showed a real layout fault: a long job title in the Job filter widened the page by 31 px at 360 px wide. The CSS now limits the filter fields to the screen width, and the test passes.

## Deviations, with reasons

1. **`api.js` gained `get(url)`.** The panel needs GET with the same error handling as the existing POST helper.
2. **The Dhaka date and time formatter lives in `applicants-panel.js`.** `api.js` had no date formatter, and U2's panel shows only days. `dhakaTime` adds "(Dhaka time)".
3. **`app.css` additions:** the header links (with an underline for the current page), step counts, the filter form, the stale-row style, field help, dialogs, choices and the history list. Filter fields are limited to the screen width, a fault found by the 360 px test.
4. **A fourth seed applicant ("Rafiq Islam", Customer Support Lead, DOCX CV).** This lets the seed show four separate end steps (Screening, Interview, Rejected, Withdrawn) while keeping one applicant at Applied.
5. **Three existing tests were edited:**
   - `jobs/tests/unit/test_rules.py`: its hired-count-zero test used the database once `hired_count` became real, so it now tests only the reserved count that U6 replaces.
   - `jobs/tests/test_us2_1_browse.py`: the U2 seed test now counts only job audit entries, because the pipeline seed writes move audit entries too.
   - `applications/tests/test_seed.py`: the U3 tests patch out `seed_pipeline` and expect four applications.
6. **`jobs/filters.py` uses the new `core.pagination.page_errors`.** This removes a clone that jscpd reported between the U2 and U4 query parsing. Its unused `Invalid` import and `PAGE_FIELDS` were removed.
7. **`core/tests/support.py`: `job_row_locked` was generalised to `row_locked(model, pk)`.** The concurrency tests need the same helper for the application row.
8. **Page links are a shared public helper, `core.pagination.page_links`.** U2's private `jobs.views._page_links` moved there unchanged, and both the jobs pages and the applicants page import it, so no app imports another app's private name. Changed after the first U4 approval request.
9. **`allowed_moves` is a list of objects (`to_step`, `kind`, `reason_required`).** This follows the security design. The C1 excerpt shows plain strings. The tests that compare targets read `to_step`.
10. **The 409 body carries `current_step` and `allowed_moves` but no `version`.** After a refusal, the screen reads the row again with `GET /api/v1/applications/{id}` to get the current version. If that read fails, it falls back to the refusal body.
11. **CV file names:** for a non-ASCII original name, Django writes only `filename*=utf-8''…`, with no ASCII fallback. The test checks that form.
12. **OpenAPI additions:**
    - `MoveConflictSerializer` documents the 409 body.
    - `ENUM_NAME_OVERRIDES` gives a single `StepEnum`, so `--fail-on-warn` passes.
    - `interviews` was added to `INSTALLED_APPS` and to the import-cycle areas.
13. **AC4.7.2 Dhaka display:** it is tested through the page's applied date (server side), the Vitest formatter test and the e2e history test. The API returns UTC, as the AC requires.
14. **Later-Unit criteria:**
    - AC4.3.6, AC4.4.2 and AC4.6.5 are completed in U5. AC4.4.2's rule-table row is still unit-tested here.
    - AC4.6.6 is completed in U6.
    - AC5.6.x, AC6.6.x, AC6.9.x and AC6.10.x appear upstream and are marked N/A, with the U4 seam each one will use. U4 builds only the stubs.
15. **NFR log test names:** the log tests are named after the nfr-design ids (NFR6.8, NFR6.9, NFR6.10). Traceability maps them to NFR6.7.

## Changes after the first U4 approval request

The person asked for two changes before approving U4.

1. **Pipeline history is now append-only in the database too.**
   - The approved SRS says PipelineEvent is "never edited or deleted" (FR4.7). Its design rationale says hard rules hold "in the database, not only in code".
   - Before this change, the refusal lived only in the model and queryset, so raw SQL could still change history.
   - Migration `0003_pipeline_event_append_only_trigger` adds a PostgreSQL trigger that refuses every row UPDATE and DELETE with "Pipeline history is append-only". Its reverse drops the trigger.
   - TRUNCATE is left alone, because only the test database reset uses it.
   - Tests were written first and failed before the migration:
     - `test_ac4_7_4_the_database_refuses_raw_sql_that_edits_or_deletes_a_history_entry` (update and delete);
     - `test_ac4_7_4_the_database_still_accepts_new_history_entries_in_bulk`.
   - `AuditEntry` (U1) is still protected in code only. It was left unchanged to keep this change to U4.
2. **The private cross-app import is gone.**
   - `page_links` now lives in `core.pagination`, with two unit tests.
   - `jobs/views.py` and `applications/views.py` both import it from there. Behaviour is unchanged.

Results after the change:

| Command | Result |
|---|---|
| `make test` | pytest 716 passed, 99 %. Vitest 83 passed, 95.2 % lines. Playwright 52 passed. |
| `make lint` | exit 0 |
| `make audit` | exit 0, no known vulnerabilities |

No acceptance criterion and no scope changed.
