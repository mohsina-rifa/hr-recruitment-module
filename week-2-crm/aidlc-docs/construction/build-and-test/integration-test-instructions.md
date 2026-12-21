# Integration Test Instructions (Standard strategy)

Strategy: Standard (aidlc-state.md). Integration tests cover key boundaries and cross-unit interactions: the API against PostgreSQL, the database guards, and the browser journeys.

## Suites and commands
- Unit, API and database guard tests (`tests/unit`, `tests/api`, `tests/db`; real PostgreSQL triggers for history append-only and terminal-row immutability; one good and one bad request per endpoint): `make test-api`, coverage report `reports/api-coverage.xml`, floor 80% line coverage.
- Lead search browser journey: `e2e/search.spec.mjs` (Chromium, Bangla name, keyboard only).
- Lead search (AC1.5.5, NFR8): `tests/api/test_leads_api.py` (Bangla and English notes and names, role scope, paging, 200 and 201 character limits) and the lead list page test.
- Browser journeys (Playwright, Chromium, 375 px): `make test-e2e` (config `e2e/playwright.config.mjs`), specs in `e2e/`. Each run creates its own lead and a random far-future slot.
- Screen tests (Vitest with the DOM emulator): `make test-screen` (`npx vitest run --coverage`), floor 65% line coverage. These are integration evidence, not browser evidence.

## Environment
- `make test-api` and `make test-e2e` start the database through `db-up` (Compose `database` service on `127.0.0.1:${POSTGRES_PORT}`).
- Seed credentials come from `.env` (`SEED_MANAGER_*`, `SEED_SALESPERSON_PASSWORD`). Use the synthetic seed values; never a real password.

## Data management
- Tests run against the test database created by Django. Development data is not reset, deleted or altered by any suite.
- E2E repeat runs rely on per-run leads and random slots, not on a clean database.
