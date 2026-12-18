# Code Generation Plan — u3-apply

BMAD agent: Dev (James)

## Summary

- Builds: applying once to an open job with a real PDF or DOCX CV: the `Application` table, the CV check and private storage, `ApplyService`, the public apply API and the no-JavaScript form on the job page, the browser checks, and the seed applications.
- Touches: new `app/applications/` modules (models, migration, rules, cv, serializers, services, api, views, middleware, seed, templates, fixtures, tests), `app/static/js/apply-form.js`, `web/tests/apply-form.test.js`, `e2e/tests/apply.spec.ts`; changes to the U2 job page template, `config/settings.py` (middleware order), `config/urls.py`, `jobs/selectors.py` (a lock getter), the seed entry point, `pyproject.toml` and `requirements*.txt` via `make lock`, `openapi.yaml`, `README.md`.
- Tests: about 60 AC-named scenario tests (API and page) for US3.1–US3.4 plus the apply-level AC2.4.1 and AC2.4.2, about 25 unit tests for the rules and CV check, 3 concurrency tests, about 8 Vitest tests and 4 Playwright flows on desktop and phone.

Sources: `functional-spec.md`, `rules.md`, `entities.md`, `frontend-components.md` (functional design); `security-design.md`, `performance-design.md`, `scalability-design.md`, `reliability-design.md`, `observability-design.md`, `logical-components.md` (NFR design); `infrastructure-specification.md`, `cicd-pipeline.md`; `contract-summary.md` C1, C6, C9; `stories.md` v0.5; SRS v1.1.

## Steps

Ordering follows the team's custom posture: acceptance scenarios first (they fail), then the code until they pass, then unit tests for the business rules, then the whole suite. The test runners from U1 are reused, so the unit-scoped commands in `unit-test-instructions.md` run before the first scenario.

### A. Ready to test

- [x] 1. Add `pypdf` and `python-docx` to `pyproject.toml` and regenerate `requirements.txt` and `requirements-dev.txt` with `make lock` (never by hand; the Dockerfile installs with `--require-hashes`). Confirm `python -m pytest app/applications --no-cov` runs (it collects nothing yet). — NFR5.18
- [x] 2. Commit CV fixtures under `app/applications/tests/fixtures/`: `real.pdf`, `real.docx`, `encrypted.pdf` (needs a password), `truncated.pdf`, `fake-pdf.txt` (starts with `%PDF-`), `image.png`, `sheet.xlsx`, `zipbomb.docx` (small file whose members declare more than 50 MB). The 5 MB and 5 MB + 1 PDFs are generated in tests. Add a pytest fixture that points `PRIVATE_MEDIA_ROOT` at a temporary folder per test. — US3.3

### B. Acceptance scenarios first (written failing)

- [x] 3. `app/applications/tests/test_us3_1_apply.py`: AC3.1.1–AC3.1.10 on the API (status and body), plus `test_ac2_4_1_accepts_an_application_at_17_59_59_utc_on_the_deadline_date` and `test_ac2_4_2_refuses_an_application_at_18_00_00_utc_on_the_deadline_date` through `ApplyService.apply` with `now` passed in; a closed job answers 409 `conflict`, a draft or missing job 404; AC3.1.9 also checks that no file was stored. — US3.1, US2.4
- [x] 4. `app/applications/tests/test_us3_2_once.py`: AC3.2.1, AC3.2.4, AC3.2.5 (two threads, one 201 and one 409 `duplicate_application`), AC3.2.6 (CV folder empty after the refused duplicate); interim `test_ac3_2_2_interim_rejected_applicant_cannot_apply_again_by_constraint` and `test_ac3_2_3_interim_withdrawn_applicant_cannot_apply_again_by_constraint`, which set the step in the database directly (the named tests come in U4). — US3.2
- [x] 5. `app/applications/tests/test_us3_3_cv.py`: AC3.3.1–AC3.3.8, plus `encrypted.pdf`, `truncated.pdf` and `zipbomb.docx` refused with 422 `cv`, an oversize body (over 5 MB + 64 KiB) refused before parsing, and AC3.3.8 asserting that no URL under `/static/` or any route serves the stored file and that the stored name is not the uploaded one. — US3.3
- [x] 6. `app/applications/tests/test_us3_4_page.py`: the no-JavaScript page flow: the form on an open job's page, no form on a closed job's page, success answers 303 to the job page which shows the confirmation (AC3.4.6), a 422 or 409 re-renders the page with that status, the name and email kept, the message beside the field and an error summary (AC3.4.3, AC3.4.4, AC3.4.5); the form asks only for three fields (AC3.1.5). — US3.4
- [x] 7. `e2e/tests/apply.spec.ts`: with JavaScript, a 6 MB file and a `.jpg` refused in the browser with nothing sent (AC3.4.1, AC3.4.2), a renamed file refused by the server with the answers kept and focus on the CV field (AC3.4.3, AC3.4.5), the duplicate message (AC3.4.4), the sending state (AC3.4.7) and the confirmation (AC3.4.6); with JavaScript off, a successful apply. Desktop and phone projects. — US3.4

### C. Implementation until the scenarios pass

- [x] 8. `app/applications/models.py` and migration `0001_initial`: `Application` with `job` (FK to `jobs.Job`), `full_name`, `email`, `email_key`, `cv_file`, `cv_original_name`, `cv_type`, `cv_size`, `snapshot_salary_min`, `snapshot_salary_max`, `snapshot_employment_type`, `step` (default `applied`), `rejected_from` (null), `version` (default 1), `created_at`; `UniqueConstraint(job, email_key, name="one_application_per_person")`, a check `snapshot_salary_min <= snapshot_salary_max`, an index on `(job, created_at)` for U4's list. — entities.md, BR1.2, BR1.3, BR3.1, NFR7.8
- [x] 9. `app/applications/rules.py`: `normalise_email` (NFC, trim, lower; the same rule as `normalise_staff_email`, sharing its helper), `valid_email`, `clean_full_name`. — BR2.1, BR2.2, BR3.1
- [x] 10. `app/applications/cv.py`: `detect_cv_type` (size 1 to 5 × 1024 × 1024; zip member size and count limits before python-docx; pypdf open, refuse when a password is needed or there are no pages; any reader exception → `Invalid(cv)`), `clean_filename`, and the private `cv_storage` under `PRIVATE_MEDIA_ROOT/cvs` with `uuid4().hex` names. — BR4.1–BR4.3, NFR5.14, NFR5.15, NFR5.19, NFR9.4
- [x] 11. `app/applications/serializers.py`: `ApplySerializer` reporting every bad field in one 422. — BR2.1–BR2.4, NFR1.7
- [x] 12. `jobs/selectors.py`: add `lock_job(job_id)` (`select_for_update` on the job row) for other areas to call, reusing U2's private helper. `app/applications/services.py`: `ApplyService.apply(job_id, full_name, email, cv, now)`: validate, save the CV, then `with locked():` lock the job, check `job_is_open(job, now, hired_count(job_id))`, insert in a savepoint with the snapshot; a `try/except BaseException` around the whole locked block deletes the stored file (missing file ignored) and re-raises; log `application.apply`. — BR1.1–BR1.3, BR3.1, BR3.3, NFR7.7, NFR7.9, NFR12.8, NFR6.6
- [x] 13. `app/applications/api.py` and `config/urls.py`: `POST /api/v1/public/jobs/{id}/applications` with `parser_classes = [MultiPartParser]`, anonymous, `CsrfChecked`, shared error body (the constraint error mapped by `core.errors`). — BR1.4, NFR5.13, NFR1.8
- [x] 14. `app/applications/middleware.py` listed before `CsrfViewMiddleware` in `config/settings.py`: refuse a body over 5 × 1024 × 1024 + 64 × 1024 on the two apply addresses (API: 422 error body; page: the job page with the size message). — NFR5.16
- [x] 15. `app/applications/views.py` and templates: `POST /jobs/{id}/apply` page view calling the same service; the apply form partial included in U2's `public/job_detail.html` only when the job is open; the confirmation partial; messages and error summary as in `frontend-components.md`. — BR2.3, BR5.2–BR5.4, NFR11.4, NFR5.17
- [x] 16. `app/static/js/apply-form.js` (Alpine CSP, like U1): browser size and extension checks, sending state, send to the API with `X-CSRFToken`, keep answers, messages beside fields, focus on the first error, confirmation on 201. — BR5.1, BR5.3, BR5.4
- [x] 17. `app/applications/seed.py` called from the seed entry point after the jobs seed: when no application exists, three invented applications at step applied on open seeded jobs through `ApplyService`, using two small seed CVs in `app/applications/seed_cvs/`; otherwise nothing. — BR6.1, NFR12.10
- [x] 18. `openapi.yaml` regenerated with the apply endpoint. — NFR10.3

### D. Unit tests for the business rules

- [x] 19. `app/applications/tests/unit/test_rules.py`: `normalise_email` (case, spaces, NFC), `valid_email` edges, `clean_full_name` with Bangla and 150/151 characters. No database.
- [x] 20. `app/applications/tests/unit/test_cv.py`: `detect_cv_type` on every fixture, 0, 1, 5 MB and 5 MB + 1 bytes, the zip limits, and `clean_filename` (path parts, control characters, 150 characters, empty fallback). No database.
- [x] 21. `app/applications/tests/test_apply_service.py`: snapshot copied and unchanged after the job is edited (AC3.1.2, AC3.1.3), file deleted on a closed-job refusal, on a forced database error and on `TryAgain`; the log event has no personal data; a 5 MB upload arrives as a temporary file; `makemigrations --check --dry-run` through `call_command`.
- [x] 22. `app/applications/tests/test_concurrency.py`: two identical applies at once, and an apply and a close of one job at once.
- [x] 23. `app/applications/tests/test_seed.py`: first run adds the applications through the service; a second run and a database with an existing application change nothing (rows and CV folder compared).
- [x] 24. `web/tests/apply-form.test.js`: size and extension checks, sending state, 201, 422 and 409 handling, focus.

### E. Whole suite and records

- [x] 25. `make lint`, `make audit`, `make test` all green; floors API ≥ 80%, web ≥ 65%.
- [x] 26. README: the apply form, where CVs are stored, and that `docker compose down -v` removes CVs with the database.
- [x] 27. Write `code-summary.md`, `source-manifest.json` and `traceability.json` for every U3 AC and BR, with AC3.2.2 and AC3.2.3 marked as completed in U4 and AC3.1.4's recruiter view checked again in U4.

## Assumptions

- Step 8 adds an index on `Application (job, created_at)`, which no requirement names; U4's applicant list for a job reads by job in date order, and adding it now avoids a second migration.

## Story-to-step traceability

| Story | Steps |
|---|---|
| US3.1 | 3, 8, 9, 11, 12, 13, 15, 17, 19, 21 |
| US3.2 | 4, 8, 12, 21, 22 |
| US3.3 | 2, 5, 10, 14, 20 |
| US3.4 | 6, 7, 15, 16, 24 |
| Carried from U2 | AC2.4.1 and AC2.4.2 apply tests in 3 |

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
