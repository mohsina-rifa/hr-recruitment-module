# Unit Test Instructions — u6-offers

BMAD agent: Dev (James)

## Prerequisites

- `make install` has been run.
- The database is running: `make db` starts PostgreSQL on 127.0.0.1:55432.
- The test runners are U1's: pytest with pytest-django, Vitest in `web/`, and Playwright in `e2e/`, whose config starts the app.

## Unit-scoped commands (run from the workspace root)

```
# U6 scenario, service, concurrency and seed tests
python -m pytest app/offers/tests --cov=app/offers --cov-report=term-missing

# Offer rules only (no database, no network)
python -m pytest app/offers/tests/unit --no-cov

# Pipeline, jobs and seed tests that now use the real offer counts and effects
python -m pytest app/applications/tests app/jobs/tests app/accounts/tests app/core/tests --no-cov

# Browser JS (offers panel, Offers page, applicants panel)
npm --prefix web run test -- tests/offers-panel.test.js tests/offers-page.test.js tests/applicants-panel.test.js

# Browser flows for offers (Playwright starts the app itself)
npm --prefix e2e run test -- tests/offers.spec.ts
```

## Coverage floors

The floors are API at least 80% line coverage and web at least 65% line coverage, measured on the whole project. Build and Test checks them on the full suite with `make test`. A Unit-scoped run above does not judge them.

## Mocking and test data

- **Time:** service calls get `now` explicitly, and API tests freeze the clock with U1's `frozen_now`. The expiry boundary tests use 23:59:59 and 00:00:00 Dhaka on the day after `expires_on` (17:59:59 and 18:00:00 UTC on that date).
- **Real database behaviour:** opening-limit races, the open-offer race and the lock-wait test run against the real database, never mocks, as `transaction=True` tests with two threads and a barrier. The test that an expiry survives a 409 also uses `transaction=True`.
- **Rollback:** the rollback tests patch `audit.services.record` to raise.
- **Test data:**
  - Applicants reach Offer through a real Completed interview, using the U5 helpers.
  - Hires go through the pipeline.
  - Clauses come from a fixture with Bangla and English text.

## Naming

Each acceptance criterion and edge case has a test named after it, for example `test_ac6_5_2_accepted_at_00_00_dhaka_on_the_day_after_expiry_answers_409_and_shows_expired`.
