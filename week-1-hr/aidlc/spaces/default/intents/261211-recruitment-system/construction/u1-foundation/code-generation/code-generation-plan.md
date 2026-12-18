# Code Generation Plan — u1-foundation

BMAD agent: Dev (James)

## Summary

- **Builds:** the Django 5.2 project skeleton under `app/` with the shared `core` (time helpers, auth, errors, headers, logging, locking), `accounts` (User, sign-in and sign-out), `audit` (AuditEntry) and `jobs` (Job create, edit, list, publish) apps; zero-count selector stubs in `applications` and `offers`; the sign-in page and the recruiter jobs panel; the idempotent seed; `openapi.yaml`.
- **Touches:** nothing existing. `.gitignore`, `CONTEXT.md` and the assignment files stay unchanged.
- **Tests:** AC-named scenario tests for US1.1–US1.5 (pytest API tests, Vitest for the jobs panel script, Playwright for sign-in and create-publish), unit tests for BR1–BR6 and the time helpers, the import-cycle test, and the interim tests for the four deferred criteria.

Sources: `functional-spec.md`, `entities.md`, `rules.md` (functional design); `performance-design.md`, `security-design.md`, `reliability-design.md`, `observability-design.md`, `logical-components.md` (NFR design); `infrastructure-specification.md`, `cicd-pipeline.md` (infrastructure design); `contract-summary.md`; `stories.md` v0.5; SRS v1.1.

## Layout

```
app/                       Django project (manage.py, config/)
  config/                  settings.py (env vars only), urls.py, wsgi.py
  core/                    time.py, auth.py, errors.py, middleware.py, locking.py, logging.py, pagination.py
  accounts/                models.py (User), api.py, views.py (login page), management/commands/seed.py
  audit/                   models.py (AuditEntry), services.py (record)
  jobs/                    models.py (Job), services.py, selectors.py, api.py, serializers.py, views.py
  applications/selectors.py  reserved/hired stub: hired_count(job_id) -> 0
  offers/selectors.py        reserved_count(job_id, now) -> 0
  templates/, static/js/   login.html, recruiter/base.html, jobs panel (Alpine CSP build)
  tests/                   per app: app/<app>/tests/
web/                       package.json, vitest.config.js, tests/ (Vitest for static/js)
e2e/                       playwright.config.ts (webServer starts the app), tests/
openapi.yaml, Makefile, docker-compose.yml, Dockerfile, .dockerignore, .env.example, README.md
pyproject.toml (+ uv/pip lock), ruff, djlint, eslint, jscpd config
```

## Steps

Ordering follows the team's custom posture: acceptance scenarios first (they fail), then the code until they pass, then unit tests for the business rules, then the whole suite.

### A. Skeleton and test runner

- [ ] 1. Project structure: `pyproject.toml` (Django 5.2, DRF 3.18, drf-spectacular 0.30, psycopg 3, gunicorn, whitenoise; dev: pytest, pytest-django, pytest-cov, ruff, djlint, pip-audit) with committed lock file; `app/manage.py`, `app/config/settings.py` reading every setting from environment variables (BR1.3, BR6.x), `INSTALLED_APPS` for core, accounts, audit, jobs, applications, offers. — US1.1
- [ ] 2. Test runner bootstrap: `pytest.ini`/`[tool.pytest]` with `DJANGO_SETTINGS_MODULE`, `--cov=app --cov-fail-under=80`; `app/conftest.py` with fixtures `recruiter`, `interviewer`, `api_client`, `frozen_now`; one smoke test to prove the runner. `web/` with Vitest V8 coverage threshold 65%; `e2e/playwright.config.ts` with `webServer` starting the app. Record the unit-scoped command in `unit-test-instructions.md`. — AC1.1.4
- [ ] 3. `docker-compose.yml` (PostgreSQL 17 with healthcheck, app waits on `service_healthy`, BR1.1), `Dockerfile` (Python 3.13 slim, non-root, gunicorn), `.dockerignore` (`.git`, `.env`, `node_modules`, caches), `.env.example` (every setting, `SEED_ON_START=true`, invented values only), `Makefile` targets `install up seed test lint audit`. — AC1.1.1, AC1.1.4

### B. Acceptance scenarios first (written failing)

- [ ] 4. `app/core/tests/test_us1_1_start.py`: `test_ac1_1_6_health_answers_200_when_database_running`, `test_ac1_1_7_health_answers_503_with_error_body_when_database_down` (DB failure simulated), `test_ac1_1_5_openapi_matches_committed_file`, `test_ac1_1_3_seed_adds_nothing_again_and_keeps_recruiter_edit`, interim `test_ac1_1_2_interim_seed_creates_recruiter_two_interviewers_and_bangla_published_job`. — US1.1
- [ ] 5. `app/accounts/tests/test_us1_2_sign_in.py`: one test per AC1.2.1–AC1.2.8 (recruiter → `/recruiter/`, interviewer → `/my/interviews`, wrong password and unknown email give the same 401 body, no CSRF → 403 `csrf_failed` and no session, sign-out 204 then 401, `caplog` holds no email/name/password, stored password starts with the slow hasher prefix). — US1.2
- [ ] 6. `app/core/tests/test_us1_3_access.py`: AC1.3.1 (every staff endpoint unauthenticated → 401 `not_authenticated`, parametrised over the URL list), AC1.3.2 (`/recruiter/` → redirect `/login`), AC1.3.3, AC1.3.4 (a test-only interviewer endpoint registered in test URLs), AC1.3.5 (raising view → 500 `server_error` with `request_id`, no traceback text). — US1.3
- [ ] 7. `app/jobs/tests/test_us1_4_jobs.py`: AC1.4.1–AC1.4.16 except AC1.4.7, each a named test checking status and body (field name in `errors`); AC1.4.16 checked on the rendered panel HTML; interim `test_ac1_4_7_interim_public_query_excludes_drafts`. — US1.4
- [ ] 8. `app/jobs/tests/test_us1_5_publish.py`: AC1.5.2–AC1.5.5 with `now` frozen at 14 June Dhaka; interim `test_ac1_5_1_interim_publish_sets_published_and_published_at_and_public_query_includes_it`. — US1.5
- [ ] 9. `e2e/tests/sign-in.spec.ts` (AC1.2.1 recruiter lands on the jobs panel) and `e2e/tests/create-publish.spec.ts` (create a Draft, publish it, see Published). — US1.2, US1.4, US1.5

### C. Implementation until the scenarios pass

- [ ] 10. `core/time.py`: `now_utc`, `to_dhaka`, `dhaka_date`, `deadline_cutoff_utc` (18:00 UTC on D), `touches_weekend`; the only time helpers in the codebase; every rule takes `now`. — BR5.1, BR5.2
- [ ] 11. `core/errors.py`: DRF exception handler mapping the 13-row SRS error table to `{"error": {"code", "message", "fields"?, "request_id"}}`; 422 for validation naming every field; 500 without stack trace. `core/middleware.py`: request id, security headers (nosniff, DENY, Referrer-Policy same-origin, CSP self with no unsafe-inline/unsafe-eval). `core/logging.py`: JSON to stderr with request id, a filter that drops email/name/password keys. — BR3.4, BR2.5
- [ ] 12. `core/auth.py`: `SessionAuth` (`authenticate_header` returns `Session` so DRF answers 401), `IsRecruiter`, `IsInterviewer`, `staff_page_required` (redirects to `/login`). `core/locking.py`: `locked(...)` running `SET LOCAL lock_timeout='5s'` inside `transaction.atomic`, mapping 40P01/55P03 to 409 `try_again`; lock order job → application → interview/offer. `core/pagination.py`: page size default 20, max 100, 101 → 422 `page_size`. — BR3.1–BR3.3, BR4.5
- [ ] 13. `accounts`: custom `User` (email unique lower-cased, `full_name`, `role` recruiter|interviewer, `is_active`; Argon2/PBKDF2 hasher), migration; `POST /api/v1/auth/login` with `csrf_protect` (one general 401 for unknown/wrong/inactive), `POST /api/v1/auth/logout` 204, `GET /login` page. — BR2.1–BR2.6
- [ ] 14. `audit`: `AuditEntry` (actor nullable, action, target_type, target_id, details JSON, created_at), migration, `record(actor, action, target, details)` service; no update or delete path. — BR5.4
- [ ] 15. `jobs`: `Job` model with DB checks `openings >= 1` and `salary_min <= salary_max`, migration; `services.create_job`, `edit_job` (row lock, openings ≥ `hired_count + reserved_count(now)`, published deadline rule), `publish_job` (409 if not draft, 422 `deadline` if `deadline < dhaka_date(now)`, sets `published_at`, audit `job.published` in the same transaction); `selectors.public_jobs(now)` excluding drafts; `job_is_open(job, now, hired)` (moved to u2-public-jobs, see Reconciliation); endpoints `GET/POST /api/v1/jobs`, `GET/PATCH /api/v1/jobs/{id}`, `POST /api/v1/jobs/{id}/publish`. — BR4.1–BR4.7, BR5.1–BR5.4
- [ ] 16. `applications/selectors.py` `hired_count(job_id) -> 0` and `offers/selectors.py` `reserved_count(job_id, now) -> 0`, each with a docstring naming the Unit that replaces it (U4, U6). — BR4.7
- [ ] 17. Screens: `templates/login.html`, `templates/recruiter/jobs.html` (list, empty state "No jobs yet" with Create job, create/edit form, publish action), `static/js/jobs-panel.js` (Alpine CSP component, fetch with CSRF header), `/my/interviews` placeholder page that later Units fill. Real labels, one style, keyboard usable, readable on a phone. — US1.4, US1.5
- [ ] 18. `accounts/management/commands/seed.py`: imports inside the command (R-07); runs only when `SEED_ON_START=true`; creates users whose email is absent (one recruiter, two interviewers, invented addresses, password from env); creates jobs only when no job exists (published jobs, one with a Bangla title); never deletes or updates. Entry script runs `migrate` then `seed`. — BR1.2, AC1.1.3
- [ ] 19. `openapi.yaml` generated by drf-spectacular and committed; `make openapi` regenerates it. — AC1.1.5

### D. Unit tests for the business rules

- [ ] 20. `app/core/tests/unit/test_time.py` (cutoff at 17:59:59/18:00:00 UTC, Dhaka date at 23:59 and 00:00 Dhaka, weekend), `test_errors.py`, `test_pagination.py`, `test_logging_filter.py` — no database.
- [ ] 21. `app/jobs/tests/unit/test_rules.py`: publish rule, deadline-edit rule, openings-lowering rule with mocked `hired_count`/`reserved_count`, `job_is_open` (moved to u2-public-jobs, see Reconciliation) — no database.
- [ ] 22. `app/core/tests/test_import_cycles.py`: imports every app module, including `accounts.management.commands.seed`, in a fresh interpreter and fails on a circular import.
- [ ] 23. `web/tests/jobs-panel.test.js`: Vitest for empty state, validation message rendering, publish button state.

### E. Whole suite, environment and docs

- [ ] 24. Lint configs: ruff (incl. `C901` max 15), djLint, ESLint, jscpd (< 5%); `make lint` and `make audit` (pip-audit, npm audit) clean.
- [ ] 25. `make test` runs pytest with coverage (≥ 80%), Vitest (≥ 65%) and Playwright with its HTML report. Whole suite green.
- [ ] 26. `README.md`: start (`cp .env.example .env`, `docker compose up`), tests (`make install`, `make test`), invented seed sign-ins, no real secrets. — AC1.1.8
- [ ] 27. Write `code-summary.md`, `source-manifest.json` and `traceability.json` for every AC1.x.y and BR.

## Story-to-step traceability

| Story | Steps |
|---|---|
| US1.1 | 1–4, 18, 19, 22, 24–26 |
| US1.2 | 5, 9, 11, 13 |
| US1.3 | 6, 11, 12 |
| US1.4 | 7, 9, 12, 15–17, 21, 23 |
| US1.5 | 8, 9, 10, 14, 15, 17, 21 |

## Deferred criteria (interim tests in this Unit)

AC1.1.1 → release check in step 25 and the U2 page test; AC1.1.2 → interim seed test (step 4), full in U6; AC1.4.7 → public-query unit test (step 7), page test in U2; AC1.5.1 → publish API and public-query test (step 8), list test in U2.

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

## Reconciliation after approval (2026-12-17)

- Step 2 / test instructions: the approved rules-only command used `-p no:django_db_setup` and the e2e command used `npx --prefix e2e playwright test …`; neither worked. They are now `--no-cov` and `npm --prefix e2e run test`. No test, floor or scope changed.
- Step 11: the error body is flat as the contract and SRS define it, not nested under `"error"`.
- Step 21: `job_is_open` moved to u2-public-jobs (review R2).
- Step order: AC1.1.1, AC1.1.4 and AC1.1.8 tests were written after their code (see code-summary.md).
