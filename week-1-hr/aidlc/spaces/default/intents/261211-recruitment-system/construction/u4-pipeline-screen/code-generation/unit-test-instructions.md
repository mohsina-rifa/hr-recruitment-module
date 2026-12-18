# Unit Test Instructions — u4-pipeline-screen

BMAD agent: Dev (James)

## Prerequisites

- `make install` has been run.
- The database is running (`make db`, PostgreSQL on 127.0.0.1:55432).
- The test runners are U1's: pytest with pytest-django, Vitest in `web/`, and Playwright in `e2e/`, whose config starts the app.
- Tests that read CVs write them to a temporary `PRIVATE_MEDIA_ROOT` for each test.

## Unit-scoped commands (run from the workspace root)

```
# U4 pipeline, list, history, CV, concurrency and seed tests, with the U3 tests in the same area
python -m pytest app/applications/tests --cov=app/applications --cov-report=term-missing

# Move-rule and paging unit tests only (no database, no network)
python -m pytest app/applications/tests/unit/test_moves.py --no-cov

# Criteria carried from U2 and U3
python -m pytest app/applications/tests -k "ac2_4_5 or ac3_2_2 or ac3_2_3" --no-cov

# Import-cycle test with the new interviews area
python -m pytest app/core/tests/test_import_cycles.py --no-cov

# U2 paging regression after the shared helper
python -m pytest app/jobs/tests/test_us2_1_browse.py app/jobs/tests/test_us1_4_jobs.py --no-cov

# Append-only history, including the database trigger (raw SQL UPDATE and DELETE refused)
python -m pytest app/applications/tests/test_us4_7_history.py -k ac4_7_4 --no-cov

# The shared page_links helper (no database)
python -m pytest app/core/tests/unit/test_pagination.py --no-cov

# Browser JS (applicants panel)
npm --prefix web run test -- tests/applicants-panel.test.js

# Browser flows for the pipeline (Playwright starts the app itself)
npm --prefix e2e run test -- tests/pipeline.spec.ts
```

## Coverage floors

The floors are API at least 80% line coverage and web at least 65% line coverage, measured on the whole project. Build and Test checks them on the full suite with `make test`. A Unit-scoped run above does not judge them.

## Mocking and test data

- **Time:** pass `now` explicitly to `PipelineService.move`. The page tests check Dhaka display for a UTC instant.
- **Interview and offer checks:** U4's temporary versions answer false or 0. Side-effect tests patch `interviews.services.cancel_scheduled` and `offers.services.withdraw_open_offer` to check that they are called, or to make them raise.
- **Applications at any step:** tests set the step directly through the helper in `support.py`. The named carried tests (AC3.2.2, AC3.2.3) use real moves on an open job instead.
- **Hired:** the `hired_count` integration test sets applications to Hired directly, as `unit-of-work.md` states.
- **Concurrency:** tests use real threads against the real database (`transaction=True` tests), not mocks. The lock-wait test holds the row lock from a second connection for more than 5 s.
- **Test data:** users come from the U1 fixtures (one recruiter, one interviewer), and jobs from `app/jobs/tests/factories.py`. Applicants are invented, with Bangla and English names and reasons.

## Naming

Each acceptance criterion and edge case has a test named after it, for example `test_ac4_3_2_moving_back_without_a_reason_answers_422_naming_reason`.
