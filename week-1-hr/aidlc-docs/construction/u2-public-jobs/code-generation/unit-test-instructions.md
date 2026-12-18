# Unit Test Instructions — u2-public-jobs

BMAD agent: Dev (James)

## Prerequisites

As in U1: `cp .env.example .env`, `make install`, and `docker compose up -d db` for database tests.

## Unit-scoped commands (run from the workspace root)

```
# U2 API, page and rule tests
python -m pytest app/jobs/tests --cov=app --cov-report=term-missing

# Rule-only unit tests (no database, no network)
python -m pytest app/jobs/tests/unit --no-cov

# Browser JS (jobs panel close and reopen)
npm --prefix web run test -- --coverage

# Browser flows (Playwright starts the app itself)
npm --prefix e2e run test

# Review-fix round: reopen audit, page fallback, seed idempotence
python -m pytest app/jobs/tests -k "ac2_5_6 or page_fallback or seed" --no-cov

# Whole gate before returning for approval
make lint
make audit
make test
```

## Coverage floors

API at least 80% line coverage; web at least 65% line coverage. Build and Test checks both on the full suite (`make test`); they are never lowered.

## Mocking and test data

- Time: pass `now` explicitly; boundary tests use 17:59:59 and 18:00:00 UTC on the deadline date.
- Full jobs and reopen refusals: patch `applications.selectors.hired_count` / `hired_count_subquery` and `offers.selectors.reserved_count` to return set values; real counts arrive in U4 and U6.
- Jobs come from `app/jobs/tests/factories.py` with invented Bangla and English text.

## Naming

Each scenario test is named after its criterion, for example `test_ac2_4_4_job_read_after_cutoff_is_closed_and_not_listed`.
