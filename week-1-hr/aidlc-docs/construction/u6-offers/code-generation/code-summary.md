# Code Summary — u6-offers

BMAD agent: Dev (James)

## What was built

All 29 plan steps are done (1–28 and 26a). The build was stopped part way through once and resumed: steps 1–13 (test support, every AC-named scenario test and the Playwright flows) and most of the code for steps 14–21 were written by the first run; the resumed run checked that work, fixed what was broken and finished steps 14–28. The full file list is in `source-manifest.json` (66 files). `traceability.json` maps every U6 acceptance criterion, business rule and detailed NFR, plus the carried criteria AC1.1.2, AC2.3.5, AC2.5.3 and AC4.6.6, to their tests. It has 124 ids, all covered, and every test it names exists in the file it names.

- **Data (`offers/models.py`, migration `0001_initial`):**
  - `Clause`: `group` (common, permanent or contract), `title` (up to 200 characters), `body` and `position`. Seeded only; no endpoint changes it.
  - `Offer`: `application` and `created_by` (both `PROTECT`), `salary` (BDT), `employment_type`, `snapshot_differs`, `status` (draft, sent, accepted, declined, expired or withdrawn), `expires_on` (a Dhaka date, optional until sent), `sent_at`, `responded_at`, `withdrawn_at` and `created_at`.
  - `OfferClause`: the clause's title, body and position copied into one offer when it is created, so a later catalogue edit never changes a letter.
  - Constraints: the check `offer_salary_not_negative` (mapped in `core.errors.CHECK_FIELDS` to `salary`, so a raw negative salary answers 422) and the partial unique index `one_open_offer` on the application for Draft, Sent and Accepted offers (mapped to 409 `open_offer_exists`).
  - The migration depends on applications `0003` and the user model. No index beyond the foreign keys and `one_open_offer`.
- **Rules (`offers/rules.py`, no database):**
  - The transition table: Draft → Sent or Withdrawn; Sent → Accepted, Declined, Expired or Withdrawn; Accepted → Withdrawn; Declined, Expired and Withdrawn are final.
  - `offer_is_expired` and `status_on_read`: a Sent offer is Expired from `deadline_cutoff_utc(expires_on)`, 00:00 Dhaka the next day.
  - `clauses_for`: the common clauses, then the type's clauses, each by position.
  - `snapshot_warnings`: the salary range and the type against the application's snapshot, each with both values.
  - `salary_in_range`, `reserves_opening`, `openings_left`, and the checks for create, send, the expiry change, the response and the withdrawal, with every message the API shows.
- **Selectors:** `ids_of`, `get_offer`, `for_application`, `for_job` (one job or every job, with the status filter following the expired view), `get_for_update`, `lapsed_for_update`, `open_for_update`, `catalogue`, the real `reserved_count` (one query) and the real `has_accepted_offer`.
- **Service (`OfferService`):** `create`, `update_expiry`, `send`, `respond` and `withdraw`.
  - Each checks its fields before any lock, then runs `_settle` (its own `locked()` block, committed, so a stored expiry survives a later 409), then locks the job, the application and the offer in that order (C9), checks, writes and audits in one transaction.
  - Send counts `hired_count + reserved_count(now)` under the job lock.
  - Each call writes one `offer.<action>` log line with ids and the result only.
  - The real `withdraw_open_offer` runs inside the pipeline's move, settles lapsed offers in place, withdraws the open offer with `by_pipeline: true`, and logs only once the move commits.
- **API (`offers/api.py`, `offers/serializers.py`, `config/urls.py`):** the ten endpoints of the functional-spec table, including `GET /api/v1/offers?job=&status=` for the Offers page (the person's decision Q1 A; the contract's u6 path list names it and `openapi.yaml` matches). Writes use `RoleBeforeCsrf` (the role before CSRF); reads use `IsRecruiter`. `openapi.yaml` was regenerated with `make openapi` (`--validate --fail-on-warn`).
- **Pages:** the Offers page at `/recruiter/offers?job=&status=` (server-rendered first page, filters and pager in the link, working without JavaScript), the printable letter at `/offers/{id}/letter` (whole in the HTML, NFC-normalised Bangla, `@media print` rules hiding the header and everything marked `no-print`), an Offers link in the recruiter header, and an Offers button and dialog on the Applicants page.
- **Scripts:** `offers-panel.js` (the dialog: create, the expiry date, send with the warning repeated, response and withdraw, with loading, empty and error states in words) and `offers-page.js` (filters and paging in the link, and the letter's Print button). Both use `x-text` only.
- **Seed (`offers/seed.py`, called after `seed_interviews`):** adds the clause catalogue (7 clauses, 2 of them in Bangla) when it is empty; when no offer exists, moves Arif (at Interview with a Completed interview) to Offer through `PipelineService`, then creates an offer at the middle of his job's current salary range and sends it, expiring 14 days later. The message now ends "… N interviews and N offer(s) added."
- **Carried criteria closed here:** AC1.1.2 (`test_seed.py`), AC2.3.5 and AC2.5.3 (`test_us6_6_openings.py`, with real hires) and AC4.6.6 (`test_us6_9_hire.py`). No placeholder function remains: `reserved_count`, `has_accepted_offer` and `withdraw_open_offer` are real, and the last stub tests were replaced.

## Test results (final run)

| Command | Result |
|---|---|
| `make lint` | exit 0. Ruff (with C90 max complexity 15): all checks passed. ruff format: clean. djLint lint and check: 0 errors. ESLint: clean, 0 warnings. jscpd: **0 clones**. |
| `make audit` | exit 0. pip-audit: no known vulnerabilities. npm audit (web and e2e): 0 vulnerabilities. |
| `make test` | exit 0. pytest: **1248 passed**, API line coverage **99.40 %** (floor 80 %). Vitest: **157 passed** in 9 files, web line coverage **95.76 %** (floor 65 %; statements 94.75 %). Playwright: **74 passed** (37 tests × desktop and phone). |

U5 finished at pytest 904, Vitest 123 and Playwright 64.

New U6 tests:

- **pytest (342 in `app/offers`):**
  - 227 scenario tests in `test_us6_1_create.py` … `test_us6_10_withdraw.py` and `test_us6_concurrency.py`;
  - 87 unit tests in `unit/test_rules.py`, which need no database;
  - 22 service tests in `test_service.py`;
  - 6 seed tests in `test_seed.py`.
  - Also `test_nfr12_22_the_offer_checks_and_both_counts_reflect_real_offers` in `app/applications/tests/test_pipeline_service.py`.
- **Vitest (34):** 24 in `offers-panel.test.js`, 7 in `offers-page.test.js`, and 3 Offers-dialog cases added to `applicants-panel.test.js`. Shared data is in `offer-fixtures.js`. Line coverage: `offers-panel.js` 98.4 %, `offers-page.js` 100 %.
- **Playwright:** 5 tests in `offers.spec.ts`, each run on desktop and phone.

The tests cover each area the person asked to have checked:

| Area | Tests |
|---|---|
| Conditional clauses: common plus the type's only, in order, frozen copies | AC6.1.2, AC6.1.3, AC6.1.8 (stored out of position order), AC6.1.5 (a later catalogue edit leaves the letter unchanged), AC6.2.2 (a type change uses the contract clauses), and the `clauses_for` unit tests |
| Salary range validation | AC6.1.1 at both ends, BR1.3 below and above the range, against the job's current range rather than the snapshot, missing, not whole and negative salaries, and a raw negative salary refused by `offer_salary_not_negative` |
| The salary and type snapshot warning | AC6.2.1–AC6.2.5, repeated on the offer read before sending, in words in the dialog (Vitest) and in the browser |
| Every permitted and forbidden transition | the 36-pair transition table in the unit tests, plus AC6.3.3, AC6.3.5, AC6.4.3, AC6.4.4, BR4.1, BR8.2 and AC6.9.5 through the API |
| Mandatory withdrawal reason | BR8.2 blank, missing, 500 accepted and 501 refused, NFC and trimmed, markup kept as text, and the dialog's own check |
| Dhaka expiry at 23:59:59 and 00:00:00 | AC6.5.1–AC6.5.5, the reserved count at both instants, a Friday expiry date, and the stored expiry surviving the 409 (`transaction=True`) |
| Concurrent offer operations (real two-thread tests) | AC6.6.3 (two sends for the last opening), AC6.6.7 (a send against an openings decrease), AC6.7.5 (two creates at once), and a send waiting over 5 s for the job answering 409 `try_again` |
| Opening limits | AC6.6.1, AC6.6.2, AC6.6.4–AC6.6.6, AC6.5.4 and the `check_opening` unit tests |
| Reservations never double-count a hired applicant | AC6.9.3, `reserves_opening` for Hired with Accepted, and the NFR12.22 counts test |
| Automatic withdrawal on Rejected, Withdrawn and back to Interview, with rollback | AC6.10.1–AC6.10.6 and AC6.10.8, a lapsed offer stored Expired instead, no `ok` log line for a rolled-back move |
| The job closing when its openings are filled | AC2.3.5, AC2.5.3, AC6.9.4 and AC6.9.6 with real hires |
| Role-based access (401, 403, 404, role before CSRF) | NFR5.29 on every endpoint and page, AC6.1.6, AC6.8.5, AC6.8.6, unknown offers and applications, NFR5.30 |
| Audit history | AC6.3.6, AC6.4.6, AC6.10.4 and the per-action details in `test_service.py`, including a failing audit write rolling back each write |
| Printable Bangla and English letters | AC6.8.1–AC6.8.8, NFC-normalised Bangla and the Bangla font, markup shown as text, and the printed page in the browser |

## Test-first evidence

The custom posture orders the AC-named scenario tests first. **The failing-first run was not recorded.** The first run wrote the scenario tests (steps 2–13) and much of the code, but it left no record of running the scenario tests before the code existed: `memory.md` held no entries and no earlier summary existed. The file times show the scenario tests (16:53–16:59) were written before the models, rules and services (17:02–17:16), but I cannot show that they were run and failed then, so no failing count is claimed here.

When the build resumed, the offer suite already passed (227 passed). The unit, service and seed tests and the Vitest tests were then written after the code, as the posture orders.

The first full Playwright run of the resumed build failed 4 of 5 offer tests on desktop with 409 `interviewer_clash` in the set-up. `pastWorkingDay()` put tests 2 days apart and moved a Friday or Saturday back by up to 2 days, so two tests could book Farhana at the same hour. The tests are now 3 days apart. One more desktop failure followed: the Create offer button was not focused after loading, because Alpine's `x-show` reveals an element one animation frame later. That was a product bug, fixed in `focusOffers` and covered by a new Vitest case.

## Earlier tests changed, with reasons

1. **`app/applications/tests/test_pipeline_service.py`:** `test_br5_1_the_temporary_offer_checks_answer_false_until_u6` was removed (the stubs are gone) and replaced by `test_nfr12_22_the_offer_checks_and_both_counts_reflect_real_offers` (step 25).
2. **`app/jobs/tests/unit/test_rules.py`:** `test_the_reserved_count_is_zero_until_u6_replaces_it` was removed, with its import. `reserved_count` is real now and needs the database; it is tested in `app/offers/tests`.
3. **`app/applications/tests/test_seed.py`:** `test_br6_1_the_first_seed_moves_applicants_through_the_pipeline_service` now expects Arif at `offer` and 6 moves instead of 5, because the offer seed moves him on (AC1.1.2).
4. **`app/interviews/tests/test_seed.py`:**
   - `test_nfr12_17_the_first_seed_books_through_the_service_one_scheduled_and_one_completed` now expects the upcoming interview `cancelled`: the offer seed moves Arif away from Interview, which cancels it (u5 BR5.2).
   - `test_the_seed_message_names_the_interview_count` expects the new message with 6 moves and the offer count.
   - Its `seed` fixture moved to `app/interviews/tests/conftest.py` and `THURSDAY_NOON` to `app/interviews/tests/support.py`, so the offer seed tests share them (jscpd).
5. **`e2e/tests/interviews.spec.ts` and `e2e/tests/helpers.ts`:** the hold-then-fail route set-up of the loading and error test moved to `holdThenFail` in `helpers.ts`, shared with `offers.spec.ts` (jscpd). The interview test checks the same things. The first run had also changed both files; because git is not used here, I could not compare those earlier edits with the committed versions, but the whole Playwright suite passes.
6. **`web/tests/applicants-panel.test.js`:** three Offers-dialog cases were added. No existing case changed.

## Deviations, with reasons

1. **The seed's salary is the middle of the job's current range.** The first run used a fixed 100,000 BDT, which lies outside every seeded range and made `test_br6_1_seed_on_a_database_with_a_u1_job_and_an_edited_job_adds_and_changes_nothing` fail with 422 `salary`.
2. **Shared pieces added to keep jscpd at 0 clones** (the first run's code had 9 clones):
   - `core.serializers.parse_filters`, now used by the Interviews and Offers list queries;
   - the offer test support imports the interview tests' body, CSRF and audit helpers instead of copying them;
   - the `partials/filter_select.html` and `recruiter/offer_step_actions.html` templates;
   - the shared `seed` fixture and `holdThenFail` (see earlier tests changed);
   - the two AC6.5.4 tests share a fixture.
3. **Two templates were reformatted with djLint** (`recruiter/offers.html`, `recruiter/offers_dialog.html`), which `make lint` had refused.
4. **`focusOffers` waits one animation frame** after Alpine's update, so Create offer is focusable when it is focused (AC6.1.9, keyboard use).
5. **Shared code moved by the first run:** `RefusalLogged` moved to `core.auth` (used by the Interviews and Offers views), and `readQuery`, `toPaging` and `pageLink` moved to `staff-list.js` (used by the Interviews panel and the Offers page).
6. **`test_service.py` also covers** the exact answer fields, the screens never inserting HTML, the constraints in the database, a raw negative salary, and `result_of` for an unknown error.

No acceptance criterion, business rule or scope changed. No dependency was added.

## Fresh Docker build and seed check (26a)

Run on the person's own local database (`pgdata` volume), which nothing deleted: no `docker compose down -v` and no volume was removed.

1. `docker compose build --no-cache app`: exit 0.
2. `docker compose up -d --wait`: exit 0, both containers healthy. The entrypoint applied `applications.0003`, `interviews.0001_initial` and `offers.0001_initial`, which that database did not have yet, and ran the seed (**run 1**, because `SEED_ON_START=true`): "Seed done: 0 users, 0 jobs, 0 applications, 1 pipeline moves, 2 interviews and 1 offer added."
3. `docker compose exec app python app/manage.py seed` (**run 2**): "Seed done: 0 users, 0 jobs, 0 applications, 0 pipeline moves, 0 interviews and 0 offers added."

Rows per table, with a fingerprint (SHA-256 of every row's values, first 12 characters):

| Table | Before (host, before the build) | After run 1 | After run 2 |
|---|---|---|---|
| users | 3 `f72e5776e415` | 3 `f72e5776e415` | 3 `f72e5776e415` |
| jobs | 3 `9ca8cd4b0879` | 3 `9ca8cd4b0879` | 3 `9ca8cd4b0879` |
| applications | 4 `713b2fab5d3a` | 4 `624e836d42cf` | 4 `624e836d42cf` |
| pipeline events | 4 | 5 | 5 `6bd11d44eef9` |
| interviews | table not yet created | 2 | 2 `dd8653573613` |
| clauses | table not yet created | 7 | 7 `d4d4f0646381` |
| offers | table not yet created | 1 | 1 `43cd02636e45` |
| offer clauses | table not yet created | 5 | 5 `d90349c7dc3c` |
| audit entries | 7 | 14 | 14 `4deb637152fa` |

The second run added, changed and deleted nothing: every count and fingerprint is the same after run 2 as after run 1. Run 1 did what the seed is designed to do on a database seeded by an older version: no user, job or application was added; the users and jobs are unchanged; it booked the two seed interviews (none existed), added the catalogue, moved Arif from Interview to Offer (the one changed application row, plus one pipeline event), which cancelled his upcoming interview, and created and sent one offer. Nothing was deleted.

The contract's u6 path list names `/offers?job=&status=`, and `openapi.yaml` lists `GET /api/v1/offers` with the `job`, `status`, `page` and `page_size` parameters.

## Changes after the code review

- Review iteration 1: READY, four Minor findings.
- Fixed: the `offer.created` audit entry no longer stores the salary, so audit entries hold ids, statuses and dates only (BR9.1). Two tests were updated to match: `test_ac6_1_1_an_offer_for_a_permanent_job_is_a_draft_with_the_salary_and_the_jobs_type` and `test_nfr6_14_each_offer_action_is_audited_with_its_own_details`.
- Accepted as recorded: the failing-first run was not recorded; the earlier-unit e2e and shared-helper edits should be diffed by the person before committing; a few `__str__` lines are uncovered while the floor is met.
