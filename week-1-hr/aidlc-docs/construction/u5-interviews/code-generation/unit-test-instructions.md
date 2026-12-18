# Unit Test Instructions — u5-interviews

BMAD agent: Dev (James)

## Prerequisites

- `make install` has been run.
- The database is running: `make db` starts PostgreSQL on 127.0.0.1:55432, with `btree_gist` installed by U1's migration.
- The test runners are U1's: pytest with pytest-django, Vitest in `web/`, and Playwright in `e2e/`, whose config starts the app.

## Unit-scoped commands (run from the workspace root)

```
# U5 scenario, service, concurrency and seed tests
python -m pytest app/interviews/tests --cov=app/interviews --cov-report=term-missing

# Weekend and text rules only (no database, no network)
python -m pytest app/interviews/tests/unit --no-cov

# Criteria carried from U4, and U4's pipeline tests now that the real checks are in place
python -m pytest app/interviews/tests/test_us5_6_pipeline.py app/applications/tests/test_us4_3_back.py app/applications/tests/test_us4_4_reject.py app/applications/tests/test_us4_6_refused.py --no-cov

# Import-cycle test and seed command test
python -m pytest app/core/tests/test_import_cycles.py app/accounts/tests --no-cov

# Browser JS (interviews panel, My interviews, Schedule dialog)
npm --prefix web run test -- tests/interviews-panel.test.js tests/my-interviews.test.js tests/applicants-panel.test.js

# Browser flows for interviews (Playwright starts the app itself)
npm --prefix e2e run test -- tests/interviews.spec.ts
```

## Coverage floors

The floors are API at least 80% line coverage and web at least 65% line coverage, measured on the whole project. Build and Test checks them on the full suite with `make test`. A Unit-scoped run above does not judge them.

## Mocking and test data

- **Time:** service calls get `now` explicitly. API tests freeze the clock through U1's `frozen_now` fixture, so "complete at 10:59" and "at 11:00" are exact. Every time in a test is built with the `dhaka()` helper and compared in UTC.
- **Weekend cases:** each one uses a fixed calendar date whose weekday is known (for example Thursday 11 June 2026 and Friday 12 June 2026).
- **Clashes and races:** these use the real database constraints, never mocks. The race tests are `transaction=True` tests with two threads and a barrier. The lock-wait test holds the application row lock from a second connection for more than 5 s.
- **Rollback:** the rollback test patches `audit.services.record` to raise inside `cancel_scheduled`.
- **Test data:**
  - Users come from the U1 fixtures: one recruiter and two interviewers.
  - Applications at Interview are made with U4's support helper.
  - Applicants are invented, with Bangla and English names, notes and reasons.

## Naming

Each acceptance criterion and edge case has a test named after it, for example `test_ac5_3_6_thursday_23_00_to_friday_00_00_is_accepted_because_the_end_is_excluded`.
