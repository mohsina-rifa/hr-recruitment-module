# Code Generation Plan — u2-public-jobs

BMAD agent: Dev (James)

## Summary

- **Builds:** the public job list at `/` and job page at `/jobs/{id}` (server-rendered, work without JavaScript) with keyword search, department and location drop-downs, type and salary filters in the URL; the public API `GET /api/v1/public/jobs` and `GET /api/v1/public/jobs/{id}`; the is-open rule `job_is_open` and `closed_reason`; recruiter `POST /api/v1/jobs/{id}/close` and `POST /api/v1/jobs/{id}/reopen` with audit entries and Close/Reopen actions in the jobs panel; 404 and 500 pages; one index migration; the seed's closed and past-deadline jobs.
- **Touches:** U1 files `jobs/rules.py`, `jobs/selectors.py`, `jobs/services.py`, `jobs/api.py`, `jobs/serializers.py`, `jobs/views.py`, `jobs/seed.py`, `jobs/models.py` (index), `applications/selectors.py` (adds `hired_count_subquery`, still 0), `config/urls.py`, `templates/recruiter/jobs.html`, `static/js/jobs-panel.js`, `openapi.yaml`, `README.md` (public pages line).
- **Tests:** AC-named scenario tests for US2.1–US2.5 and the carried AC1.1.1, AC1.4.7 and AC1.5.1; rule unit tests (cutoff boundaries, closed reason, reopen checks with injected counts, search escaping); a query-count test; a close/reopen concurrency test; Vitest for the new panel actions; Playwright for search, job page, closed notice and close/reopen.

Sources: `functional-spec.md`, `rules.md`, `entities.md`, `frontend-components.md` (functional design); `performance-design.md`, `security-design.md`, `scalability-design.md`, `reliability-design.md`, `observability-design.md`, `logical-components.md` (NFR design); `infrastructure-specification.md`, `cicd-pipeline.md`; `contract-summary.md`; `stories.md` v0.5; SRS v1.1.

## Steps

Ordering follows the team's custom posture: acceptance scenarios first (they fail), then the code until they pass, then unit tests for the business rules, then the whole suite. The test runner from U1 is reused.

### A. Acceptance scenarios first (written failing)

- [x] 1. `app/jobs/tests/test_us2_1_browse.py`: AC2.1.1–AC2.1.5, AC2.1.9, AC2.1.10 (API and page), plus the carried `test_ac1_1_1_job_list_answers_at_root`, `test_ac1_5_1_published_job_appears_in_public_list`. — US2.1
- [x] 2. `app/jobs/tests/test_us2_2_search.py`: AC2.2.1–AC2.2.9, plus a test searching `%`, `_` and `\` that matches only literal text. — US2.2
- [x] 3. `app/jobs/tests/test_us2_3_job_page.py`: AC2.3.1–AC2.3.4, AC2.3.6–AC2.3.8, plus carried `test_ac1_4_7_draft_job_is_not_found_and_not_listed`; interim `test_ac2_3_5_interim_full_job_shows_notice_with_injected_hired_count`. — US2.3
- [x] 4. `app/jobs/tests/test_us2_4_deadline.py`: AC2.4.3, AC2.4.4 (reads at 17:59 and 18:00 UTC with `now` passed in); AC2.4.1 and AC2.4.2 as rule-level tests of `job_is_open` at 17:59:59 and 18:00:00 UTC (apply API tests come in U3). — US2.4
- [x] 5. `app/jobs/tests/test_us2_5_reopen.py`: AC2.5.1, AC2.5.2, AC2.5.4 (open again after reopen), AC2.5.5, AC2.5.6; close tests (published → closed with audit `job.closed`, draft or closed → 409, interviewer 403, unknown 404, CSRF 403); interim `test_ac2_5_3_interim_reopen_refused_when_full_with_injected_counts`. — US2.5
- [x] 6. `e2e/tests/public-jobs.spec.ts`: search and filter keep the URL and reload (AC2.3.1, AC2.3.2), job page shows closed notice in words (AC2.3.4, AC2.3.6), 360 px and keyboard pass (AC2.1.6, AC2.1.7), JavaScript off (AC2.1.8); `e2e/tests/close-reopen.spec.ts`: recruiter closes then reopens a job. — US2.1–US2.5

### B. Implementation until the scenarios pass

- [x] 7. `jobs/rules.py`: `job_is_open(job, now, hired)`, `closed_reason(job, now, hired)`, `check_close(status)`, `check_reopen(job, new_deadline, new_openings, hired, reserved, now)` — pure, `now` passed in, using `core.time`. — BR1.1, BR1.2, BR5.2–BR5.4
- [x] 8. `applications/selectors.py`: add `hired_count_subquery()` returning a 0-valued subquery expression, with a comment naming U4. — BR1.1, BR2.1
- [x] 9. `jobs/selectors.py`: extend `public_jobs(now)` to filter published, `deadline >= dhaka_date(now)` and `hired < openings` (annotated subquery), ordered `-published_at, -id`; add `get_public_job(id)` (404 for draft or missing) and `public_choices(now)` for department and location lists. — BR2.1, BR3.3, BR4.1
- [x] 10. `jobs/filters.py`: `PublicJobFilter` (django-filter) and a query serializer: `q` ≤ 100 NFC-normalised `icontains` on title or description (no manual escaping), department and location `iexact`, type enum, salary overlap with either end alone, `ordering` only `-published_at`; 422 naming each bad field. Add `django-filter` to the dependencies and lock file (SRS Tech Stack). — BR2.3, BR3.1–BR3.6
- [x] 11. `jobs/serializers.py`: NFC-normalise title, description, department and location on save. — NFR4, BR3.1
- [x] 12. `jobs/services.py`: `close_job(job_id, actor, now)` and `reopen_job(job_id, actor, deadline, openings, now)` inside `core.locking.locked`, writing `job.closed` / `job.reopened` audit entries in the same transaction; reopen sets `published_at = now`. — BR5.1–BR5.4
- [x] 13. `jobs/api.py` and `config/urls.py`: `PublicJobListView`, `PublicJobDetailView` (anonymous, shared paginator), `JobCloseView`, `JobReopenView` (`SessionAuth` + `IsRecruiter`, CSRF), checks in BR5.5 order. — BR2.2, BR4.1, BR5.5
- [x] 14. Public pages: `templates/public/job_list.html`, `templates/public/job_detail.html`, `templates/404.html`, `templates/500.html`, `jobs/views.py` public views; GET search form re-filled from the URL; notice in words; no apply form when not open (apply slot left for U3); `handler404`/`handler500` for pages. — BR3.7, BR4.2–BR4.4
- [x] 15. Recruiter panel: Close and Reopen (deadline, optional openings) actions in `templates/recruiter/jobs.html` and `static/js/jobs-panel.js`, messages beside fields. — frontend-components
- [x] 16. Migration: composite index on Job `(status, deadline, published_at)`. — NFR8.4
- [x] 17. `jobs/seed.py`: in the same run as U1's jobs (only when no job exists), add one job closed by hand through `close_job` and one published job whose deadline is past. — BR6.1
- [x] 18. `openapi.yaml` regenerated and committed with the four new endpoints. — NFR10

### C. Unit tests for the business rules

- [x] 19. `app/jobs/tests/unit/test_open_rules.py`: `job_is_open` at 17:59:59 / 18:00:00 UTC, draft, closed, full; `closed_reason` order; `check_reopen` with injected hired/reserved (deadline past, openings ≤ hired, below hired + reserved, valid). No database.
- [x] 20. `app/jobs/tests/unit/test_public_filter.py`: query validation messages (q length, type, salary order, page, page_size, ordering). No database.
- [x] 21. `app/jobs/tests/test_public_queries.py`: query-count test for the list; `test_concurrency.py` gains simultaneous close and reopen of one job.
- [x] 22. `web/tests/jobs-panel.test.js`: close and reopen actions, 409/422 messages.

### D. Whole suite and records

- [x] 23. `make lint`, `make audit`, `makemigrations --check`, `make test` all green; floors API ≥ 80%, web ≥ 65%.
- [x] 24. README: public pages and the re-seed note (`docker compose down -v`).
- [x] 25. Write `code-summary.md`, `source-manifest.json` and `traceability.json` for every U2 AC and BR, with handed-off ACs (AC2.3.5, AC2.5.3 → U6; AC2.4.5 → U4) and U3's apply tests marked.

### E. Review-fix round (Request Changes, 2026-12-17)

Same order as above: failing tests first, then the code, then the whole suite. No new feature, endpoint or document.

- [x] 26. Test first: `test_us2_5_reopen.py` AC2.5.6 asserts the exact `job.reopened` details `{status: {from, to}, deadline: {from, to}}`, plus `openings: {from, to}` only when openings changed (one case without, one with). Then `jobs/services.py` `reopen_job` reads the previous values under the lock before updating and writes them in the audit details (BR5.2, NFR6.3).
- [x] 27. Test first: a test for the `recruiter_jobs_page` page-number fallback (`jobs/views.py`): a non-number and an out-of-range `page` both answer 200 with a valid page instead of an error. Code changes only if the test shows a fault.
- [x] 28. Seed tests (BR6.1, NFR12.6): a second `seed` run leaves every job row unchanged (count and field values compared before and after); a database that already holds a U1-style job and an edited job gets no new job and no change. `jobs/seed.py` keeps one `Job.objects.exists()` guard and no delete or update path; code changes only if a test fails.
- [x] 29. `make lint`, `make audit`, `make test` green with floors held; update `code-summary.md` (review-fix section), `traceability.json`, `unit-test-instructions.md`, and sync `aidlc-docs/`.

## Story-to-step traceability

| Story | Steps |
|---|---|
| US2.1 | 1, 6, 8, 9, 13, 14, 16, 17, 21 |
| US2.2 | 2, 6, 10, 11, 20 |
| US2.3 | 3, 6, 9, 14 |
| US2.4 | 4, 7, 19 |
| US2.5 | 5, 6, 12, 13, 15, 19, 21, 22 |
| Carried from U1 | AC1.1.1 and AC1.5.1 in 1; AC1.4.7 in 3 |

## Testing Contract

```json
{
  "version": 1,
  "methodology": "custom",
  "source": "team",
  "ordering": "For each Unit, first write every acceptance criterion and edge case as a runnable scenario test named after it, then implement the code until those scenarios pass, then write the unit tests for the business rules, and run the whole suite before the Unit is done.",
  "scope": "classic",
  "test_strategy": "standard",
  "project_type": "greenfield",
  "applicable_notes": [
    {
      "layer": "org",
      "text": "We treat tests as a first-class deliverable in every Bolt. The specific\nmethodology (TDD, BDD, ATDD, or classic test-after) is affirmed at\npractices-discovery and recorded in `team.md` under this heading with explicit\n`Methodology` and `Ordering` fields; Code Generation resolves those fields\nindependently from coverage, tooling, and scope notes.\n\nWhen no posture has been affirmed, our default per scope is:\n- **Methodology**: test-after\n- **Ordering**: implement each applicable testable layer, then write and run\n  that layer's tests.\n- `mvp`, `enterprise`, `feature`, `infra` add an 80% line-coverage\n  floor and CI execution before merge.\n- `bugfix`, `security-patch` add a targeted regression for the specific\n  bug/vulnerability and require the existing suite to remain green.\n- `express` uses the Minimal strategy: requirement-driven unit tests (one per\n  requirement, with a happy-path floor per component); existing tests remain\n  green.\n- `poc`, `refactor`, `workshop`, `classic` add no extra new-test floor and require the\n  existing suite to remain green.\n\nThe active `Test Strategy` still applies in every scope and determines test\nvolume/types. Scope floors are additive; they never reduce or replace the\nselected strategy.\n\nBuild and Test verifies defined coverage floors and affirmed quality targets;\nthey may not be weakened to make a step pass.\n\nAffirm a stricter posture in `team.md` if the team commits to one."
    },
    {
      "layer": "team",
      "text": "Tests are part of every Unit's deliverable, not an add-on.\n\n- **Methodology**: custom\n- **Methodology evidence**: the person chose Q3 C, which mixes cadences: acceptance-level scenarios are written before the code (acceptance-test-first), while unit tests are written after the code (test-after). Neither `atdd` nor `test-after` alone describes that, so the methodology is `custom`.\n- **Ordering**: For each Unit, first write every acceptance criterion and edge case as a runnable scenario test named after it, then implement the code until those scenarios pass, then write the unit tests for the business rules, and run the whole suite before the Unit is done.\n- Every acceptance criterion and every edge case has at least one test, and that test is named after it (for example `refuses an application at 00:00 Dhaka time on the day after the deadline date`).\n- Unit tests cover every business rule and run away from the database and the network.\n- API tests call every endpoint at least once with good input and once with bad input, and check both the status code and the response body.\n- UI tests run the main flows in a real browser, live in their own folder (for example `e2e/`), and their config starts the app they test.\n- Tests live in their own folders, with their config, fixtures and test data committed.\n- One command (`make test` from a root `Makefile`, or the stack's own command) runs every test and writes a coverage report for each part.\n- Coverage floors: API at least 80% line coverage, web at least 65% line coverage. These floors are never lowered to make a step pass.\n- The QA checkpoints written during User Stories become the regression suite. Every bug fixed gets a test that would have caught it.\n- The whole suite passes locally before every push.\n- Test tooling is chosen with the tech stack at the architecture stage."
    }
  ],
  "obligations": {
    "strategy": "standard",
    "strategy_volume": [
      "Five to eight tests per component.",
      "Unit tests plus integration tests for key boundaries.",
      "Add E2E, performance, or security tests when requirements demand them."
    ],
    "scope_floor": [
      "Keep the existing test suite green.",
      "This scope adds no extra new-test floor beyond the selected test strategy."
    ],
    "combination_rule": "Apply every selected-strategy obligation and every scope-floor obligation; neither replaces the other, and a targeted scope regression may add the narrowest necessary test type beyond the strategy default."
  },
  "plan_profile": {
    "methodology": "custom",
    "runner_step": "Bootstrap the minimal test runner/configuration and record the exact unit-scoped command.",
    "runner_ready_before_first_test": true,
    "testable_layers": [
      "Data model / database behavior",
      "Repository / data access",
      "Business logic",
      "API / endpoint",
      "Frontend behavior"
    ],
    "steps": [
      "Project structure and production configuration skeleton.",
      "Bootstrap the minimal test runner/configuration and record the exact unit-scoped command.",
      "Custom ordering - For each Unit, first write every acceptance criterion and edge case as a runnable scenario test named after it, then implement the code until those scenarios pass, then write the unit tests for the business rules, and run the whole suite before the Unit is done.",
      "Implementation and tests - preserve that exact ordering; do not convert it to layer-local TDD.",
      "Environment/build configuration.",
      "Documentation and traceability."
    ]
  },
  "input_sha256": "sha256:df1749a2822c7aa7c886053dd3443e60cb7cb3ace25b853467201861a4808722",
  "contract_sha256": "sha256:be6ed545ad924091c3ed5de6eea43ec9b790e1c7c2c274636aecf6b1ae867396"
}
```
