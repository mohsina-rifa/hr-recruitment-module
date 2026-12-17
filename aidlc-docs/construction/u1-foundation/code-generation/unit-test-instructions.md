# Unit Test Instructions — u1-foundation

BMAD agent: Dev (James)

## Prerequisites

`cp .env.example .env`, then `make install` (Python deps from the lock file, `npm ci` in `web/` and `e2e/`, Playwright browsers). Database tests need PostgreSQL 17: `docker compose up -d db`.

## Unit-scoped commands (run from the workspace root)

```
# Python API and rule tests for this Unit
python -m pytest app/core/tests app/accounts/tests app/audit/tests app/jobs/tests --cov=app --cov-report=term-missing

# Rule-only unit tests (no database, no network)
python -m pytest app/core/tests/unit app/jobs/tests/unit --no-cov

# Browser JS (jobs panel)
npm --prefix web run test -- --coverage

# Browser flows (Playwright starts the app itself)
npm --prefix e2e run test
```

## Coverage floors

API at least 80% line coverage; web at least 65% line coverage. Build and Test checks both on the full suite (`make test`); they are never lowered.

## Mocking and test data

- Time: pass `now` explicitly; the `frozen_now` fixture gives 14 June Dhaka. Never patch `datetime` globally.
- `hired_count` and `reserved_count` are patched in rule unit tests to exercise the openings-lowering rule; they are 0 in API tests.
- Health 503: patch the DB connection check to raise `OperationalError`.
- Users and jobs come from fixtures in `app/conftest.py` with invented names and emails; no real data.
- Logs: assert with `caplog` that no email, name or password appears.

## Naming

Each scenario test is named after its criterion, for example `test_ac1_5_2_publish_with_yesterday_deadline_answers_422_deadline_and_stays_draft`.
