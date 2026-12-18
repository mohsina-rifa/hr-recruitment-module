# Code Summary — u2-public-jobs

BMAD agent: Dev (James)

## What was built

All 25 plan steps are done, and the review-fix steps 26–29 after them (see "Review-fix round" below). The full file list is in `source-manifest.json` (45 files). Every U2 acceptance criterion, business rule and detailed NFR, mapped to its tests, is in `traceability.json`; the traceability check passes on it.

- **Open rule (`jobs/rules.py`):** `job_is_open(job, now, hired)` is true only for a published job before 18:00 UTC on its deadline date with fewer hires than openings. `closed_reason` gives `closed_by_recruiter`, then `deadline_passed`, then `full`. `check_close`, `check_reopen_state` and `check_reopen` hold the close and reopen checks; every rule is given `now`.
- **Queries (`jobs/selectors.py`, `applications/selectors.py`):** `public_jobs(now)` filters in SQL before paging: published, `deadline >= dhaka_date(now)`, and `hired < openings` through `hired_count_subquery()` (a 0 value until u4-pipeline-screen makes it real), ordered `-published_at, -id`. `get_public_job` answers 404 for drafts and unknown ids. `public_choices` lists the departments and locations of open jobs.
- **Search (`jobs/filters.py`):** a query serializer validates `q` (up to 100 characters, NFC-normalised), department, location, employment type, the salary ends, `ordering` (only `-published_at`), `page` and `page_size`, and names every bad field in one 422. `PublicJobFilter` (django-filter 26.2) applies them; the keyword goes to `icontains`, so `%`, `_` and `\` are matched as text. Stored job text is NFC-normalised on save.
- **Close and reopen (`jobs/services.py`, `jobs/api.py`):** `close_job` and `reopen_job` run under the job row lock and write `job.closed` / `job.reopened` audit entries in the same transaction. Reopen sets a new deadline (today or later in Dhaka), optional new openings checked against hired plus reserved, and `published_at = now`. The views answer in BR5.5 order (401, 403 role, 403 `csrf_failed`, 404, 409, 422) and log the job id and result code only.
- **Public API:** `GET /api/v1/public/jobs` and `GET /api/v1/public/jobs/{id}`, anonymous, with the shared paginator; `openapi.yaml` regenerated with the four new endpoints.
- **Pages:** the job list at `/` and the job page at `/jobs/{id}`, server-rendered with a GET search form re-filled from the URL, so they work without JavaScript. A job that is not open shows a notice in words and no apply section. The apply section is a slot for u3-apply. New 404 and 500 pages; `handler404` and `handler500` are set.
- **Recruiter panel:** Close now (with a confirm step) and Reopen (new deadline, optional new openings, messages beside the fields) in `recruiter/jobs.html` and `jobs-panel.js`.
- **Data:** migration `0002_job_open_filter_index` adds the `(status, deadline, published_at)` index. The seed now also adds "Office Administrator", closed by hand through `close_job`, and "Graphic Designer", published 30 days ago and past its deadline. README notes the public pages and how to re-seed (`docker compose down -v`).

## Results (run on 2026-12-17)

| Check | Result |
|---|---|
| `make lint` | Exit 0. Ruff check: all checks passed (C901 limit 15). Ruff format: 92 files already formatted. djLint: 0 errors, 0 files would change. ESLint: 0 problems. jscpd: 0 clones (0.00%) in 87 files. |
| `make audit` | Exit 0. pip-audit: no known vulnerabilities. npm audit for web and e2e: 0 vulnerabilities. |
| `makemigrations --check --dry-run` | No changes detected |
| pytest (`make test-api`) | 298 passed. Line coverage 99.34% (1068 statements, 7 missed; floor 80%) |
| Vitest (`make test-web`) | 43 passed in 3 files. Lines 94.44%, statements 90.78%, branches 91.66%, functions 83.01% (floor 65% lines). `jobs-panel.js` 100% lines. |
| Playwright (`make test-e2e`) | 24 passed (12 tests on a desktop and a phone screen) |
| `make test` | All three parts green in one run |

Not run: the Docker image release check (`docker compose build app`, `docker compose up`). The tests ran against the PostgreSQL 17 container from `docker compose` and the app started by Playwright's web server.

## Test-first evidence

- The five AC-named pytest files for US2.1–US2.5 were written before any U2 code: 83 failed, 0 passed. The two Playwright specs failed the same way: 14 failed (7 tests on two screens).
- After steps 7–18 the same 83 scenarios passed. The rule unit tests, query-count tests, concurrency test and Vitest tests came after the code, as the team's custom posture says.

## Interim and handed-off criteria

| ID | Here | Final test |
|---|---|---|
| AC2.3.5 | `test_ac2_3_5_interim_full_job_shows_notice_with_injected_hired_count` | u6-offers, with real hired applicants |
| AC2.5.3 | `test_ac2_5_3_interim_reopen_refused_when_full_with_injected_counts` | u6-offers, with real offers |
| AC2.4.1, AC2.4.2 | rule-level tests of `job_is_open` at 17:59:59 and 18:00:00 UTC | u3-apply, through the apply endpoint |
| AC2.3.3 | the open job page shows the apply section | u3-apply builds the form inside it |
| AC2.4.5 | none (moves do not exist yet) | u4-pipeline-screen |
| BR1.4 | closing changes only the status | u4-pipeline-screen to u6-offers |
| AC1.1.1, AC1.4.7, AC1.5.1 (carried from U1) | `test_ac1_1_1_job_list_answers_at_root`, `test_ac1_4_7_draft_job_is_not_found_and_not_listed`, `test_ac1_5_1_published_job_appears_in_public_list` | done here |

U1's records were left unchanged.

## Departures from the plan

- **Tests written after their code:** `test_br6_1_seed_adds_a_job_closed_by_hand_and_one_past_its_deadline` is a scenario-level test but was written after the seed code.
- **AC2.5.6 test corrected:** the audit time comes from the Audit area's own clock, so the test checks it lies within the request instead of equalling the frozen clock. The audit contract was not changed.
- **AC2.1.6 test corrected:** the Playwright test now scrolls each card into view before checking that its title fits the 360 px width; without that it failed whenever the cards were longer than one screen. The check was not weakened.
- **Files changed outside the Touches list:** `core/auth.py` gained `RoleBeforeCsrf` and `CsrfChecked`, so the role check comes before the CSRF check (BR5.5); `templates/partials/field.html` gained an id prefix and error set for the reopen form; `jobs/tests/factories.py` gained `make_published_job`; U1's `e2e/tests/create-publish.spec.ts` now uses a shared `createDraftJob` helper in `e2e/tests/helpers.ts`, which removed a jscpd clone. U1's behaviour is unchanged and its tests pass.
- **Kept U1's `job_public_list` index** beside the new `job_open_filter` index.
- **Shared partial:** `public/job_facts.html` is used by the list and the job page; on the job page the date is labelled "Deadline".
- **Context7 unavailable** (invalid API key): the django-filter 26.2 API was checked in the installed sources.
- **Process slips:** the concurrency test was appended once with a shell heredoc instead of the file tools, and two scratch files were written under `build/` and then deleted.

## Review-fix round (Request Changes, 2026-12-17)

Plan steps 26–29. No new feature, endpoint or document.

### What changed

- **Reopen audit (`jobs/services.py` `reopen_job`; BR5.2, NFR6.3):** the previous status, deadline and openings are read under the job row lock before the update. The `job.reopened` details are now `{"status": {"from", "to"}, "deadline": {"from", "to"}}`, with the deadline as an ISO date, plus `"openings": {"from", "to"}` only when the openings changed. Openings given with the same value are not recorded as a change. The details still hold only job fields.
- **Jobs panel page fallback (`jobs/views.py`):** the fallback moved into `_staff_jobs_page`. A page number past the last page now falls back to the first page, like a non-number or a number below 1 already did. Before the change, `/recruiter/?page=999` showed the "No jobs yet" empty state while jobs existed, with no link back to them. The API paginator is unchanged: past the end it is still an empty page (BR4.5 of U1).
- **Seed (`jobs/seed.py`; BR6.1, NFR12.6):** no code change. It keeps one `Job.objects.exists()` guard before any write and has no delete or update path.
- **`test_concurrency.py`:** the close/reopen test read the final status from the old flat `status` detail. It now takes the expected status from the action of the last audit entry. The check is as strict as before.

### Tests added

| Test | File | Before the code change |
|---|---|---|
| `test_ac2_5_6_reopening_is_recorded_in_the_audit_trail_with_who_and_when` (updated: exact from/to details with openings) | `app/jobs/tests/test_us2_5_reopen.py` | Failed |
| `test_ac2_5_6_reopen_audit_leaves_out_openings_when_they_did_not_change` (openings not given; openings given unchanged) | `app/jobs/tests/test_us2_5_reopen.py` | Both cases failed |
| `test_jobs_panel_page_fallback_shows_the_first_page_for_a_bad_or_out_of_range_page` (`two`, `0`, `-3`, `999`) | `app/jobs/tests/test_us1_4_jobs.py` | `two`, `0` and `-3` passed at once because the code was already right; `999` failed |
| `test_br6_1_seed_run_a_second_time_leaves_every_job_row_unchanged` | `app/jobs/tests/test_us2_1_browse.py` | Passed at once; the code was already right |
| `test_br6_1_seed_on_a_database_with_a_u1_job_and_an_edited_job_adds_and_changes_nothing` | `app/jobs/tests/test_us2_1_browse.py` | Passed at once; the code was already right |

The seed tests compare every job row (all fields) and the audit entry count before and after. The page fallback test sits in the U1 jobs panel test file. It has no U2 ID in `traceability.json` because it covers the panel paginator from U1.

### Results (run on 2026-12-17)

| Check | Result |
|---|---|
| `make lint` | Exit 0. Ruff check: all checks passed. Ruff format: 92 files already formatted. djLint: 0 errors, 0 files would change. ESLint: 0 problems. jscpd: 0 clones (0.00%) in 87 files. |
| `make audit` | Exit 0. pip-audit: no known vulnerabilities. npm audit for web and e2e: 0 vulnerabilities. |
| pytest (`make test-api`) | 306 passed. Line coverage 99.53% (1074 statements, 5 missed; floor 80%) |
| Vitest (`make test-web`) | 43 passed in 3 files. Lines 94.44%, statements 90.78%, branches 91.66%, functions 83.01% (floor 65% lines) |
| Playwright (`make test-e2e`) | 24 passed |
| `make test` | Exit 0, all three parts green in one run |
