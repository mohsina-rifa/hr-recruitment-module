# Code Summary — u1-foundation

BMAD agent: Dev (James)

## What was built

All 27 plan steps are done. The full file list is in `source-manifest.json` (119 files). Every acceptance criterion, business rule and detailed NFR, mapped to its tests, is in `traceability.json`.

- **Skeleton:** a Django 5.2 project under `app/` that reads every setting from environment variables. `docker-compose.yml` runs PostgreSQL 17 with a healthcheck, and the app waits for it. The `Dockerfile` uses Python 3.13 slim, runs as a non-root user and serves with gunicorn; `.dockerignore` sits beside it. `.env.example` holds invented values only. The `Makefile` has the targets `install up db seed lint audit test test-api test-web test-e2e openapi lock`. The hashed lock files are `requirements.txt` and `requirements-dev.txt`.
- **core:**
  - `time.py` is the only place that reads the clock. Every rule is given `now`, and the deadline cutoff is 18:00 UTC on the deadline date.
  - `errors.py` maps errors to the SRS error table.
  - `middleware.py` adds the request id and the security headers.
  - `logging.py` writes JSON logs to stderr, dropping personal data.
  - `auth.py` holds `SessionAuth`, which answers 401 with `WWW-Authenticate: Session`, and the role checks.
  - `locking.py` sets a 5-second lock timeout and maps a deadlock or lock timeout to 409 `try_again`.
  - `pagination.py` uses 20 per page by default, with a maximum of 100.
  - `api.py` answers the health check.
- **accounts:** a custom `User` with lower-cased unique email and a role. Sign-in is protected by `csrf_protect` and returns one general 401 for every failure. Also sign-out, `GET /auth/me`, the sign-in page, and the seed command, which runs only when `SEED_ON_START=true` and never updates or deletes.
- **audit:** `AuditEntry` is append-only. `record()` strips personal keys from its details.
- **jobs:** `Job` has database checks. Create, edit and publish run under the job row lock, and publish writes an audit entry in the same transaction. The rules live in `rules.py`. There is a public query for published, open jobs, and the recruiter jobs panel.
- **applications / offers:** `hired_count` and `reserved_count` stubs that return 0. U4 and U6 replace them.
- **Screens:** the sign-in page, the recruiter jobs panel (list, empty state, create/edit form with field messages, publish) and the "My interviews" placeholder. They use Alpine.js CSP build 3.17.6, which is vendored, so the CSP needs no `unsafe-inline` or `unsafe-eval`.

## Results (run on 2026-12-15)

| Check | Result |
|---|---|
| `make lint` | Exit 0. Ruff check: all checks passed. Ruff format: 80 files already formatted. djLint lint: 7 files, 0 errors; format check: 0 files would change. ESLint: 0 problems. jscpd: 0 clones (0.00%). |
| `make audit` | Exit 0. pip-audit: no known vulnerabilities. npm audit for web and e2e: 0 vulnerabilities. |
| `makemigrations --check` | No changes detected |
| pytest (`make test-api`) | 168 passed. Line coverage 98.85% (floor 80%) |
| Vitest (`make test-web`) | 30 passed in 3 files. Lines 92.3%, statements 88.28%, branches 90%, functions 78.94% (floor 65% lines) |
| Playwright (`make test-e2e`) | 10 passed (5 tests on a desktop and a phone screen). HTML report in `coverage/e2e-report/` |
| `make test` | Exit 0 |
| Release check (AC1.1.1 interim) | `docker compose build app`, then `docker compose up -d --wait app`: both containers healthy. `/api/v1/health` answered 200 with the four security headers, `/login` answered 200, and the log showed "Seed done: 3 users and 3 jobs added." |

## Interim criteria

These criteria are partly built here, and their later part is tested in the Unit that builds it:

- AC1.1.1: release check here; the job list page at `/` is built in U2.
- AC1.1.2: users and published jobs are seeded here; the full seed comes in U6.
- AC1.4.7: the public query is built here; the public page comes in U2.
- AC1.5.1: the publish API and public query are built here; the public list page comes in U2.

## Departures from the plan

- **Error body shape:** the error body is flat (`{"status","code","message","fields"?,"request_id"}`), as in the contract and the SRS, not nested under `"error"` as the plan's step 11 wording had it.
- **Extra endpoint:** `GET /api/v1/auth/me` was added because the contract assigns it to U1.
- **Extra files:**
  - `core/api.py`, `core/schema.py` and `core/serializers.py`.
  - `static/js/api.js`, `session.js` and `main.js`.
  - Vitest files `api.test.js` and `session.test.js`.
  - `core/tests/test_locking.py`, `jobs/tests/test_concurrency.py` (a real lock wait of more than 5 seconds gives 409, as the NFR scalability design asks), and `audit/tests/test_audit.py`.
- **Test-first order broken for three criteria (team Testing Posture deviation):** the team rule is to write each acceptance scenario before the code. For AC1.1.4 (`make test`) and AC1.1.8 (README) the tests were written after the Makefile and README already existed, and for AC1.1.1 the named interim test was added in the review-fix round after the code. These tests were never seen failing against missing code, so they prove the behaviour exists but not that the test would have caught its absence. All other AC tests were written first and failed before the code. This is recorded as a deviation, not hidden.
- **Alpine file location:** Alpine is vendored in `app/static/lib/` rather than `vendor/`, because `.gitignore` ignores `vendor/`.
- **Database port:** PostgreSQL is published on `127.0.0.1:55432`, because port 5432 was already in use on this machine.
- **Test instructions reconciled with the approved plan:** two commands in the approved `unit-test-instructions.md` did not work as written and were changed after approval (the plan approval check was off, so the person was not asked again; the person then asked for this reconciliation at the U1 checkpoint):
  - The e2e command `npx --prefix e2e playwright test …` does not find the config. Use `npm --prefix e2e run test` (or `make test-e2e`).
  - A rules-only pytest run fails the 80% floor, because `--cov-fail-under=80` is in `addopts`. Add `--no-cov` for a partial run.
- **Context7:** library APIs could not be checked with Context7 (the API key was rejected). I checked them by reading the installed package sources and running the code.

## Review-fix round (2026-12-17)

The person asked for changes at the U1 checkpoint. Done:

- **R1 (NFC):** staff email lookup now normalises to NFC before trimming and lower-casing (`accounts/models.py`), with unit tests in `accounts/tests/unit/test_email.py`. NFC for job text search is carried to u2-public-jobs, the first Unit that compares free text.
- **R2 (dead code):** `job_is_open` and its four unit tests were removed; u2-public-jobs builds the is-open rule. `public_jobs` stays: the approved deferred table requires interim tests for AC1.4.7 and AC1.5.1 on the public query, and U2 extends it.
- **R3 (AC1.1.1):** added `test_ac1_1_1_interim_migrations_are_applied_and_health_answers_on_start`.
- **R4 (test-first order):** recorded honestly above.
- **`.gitignore`:** `__pycache__/` and `*.py[cod]` added.
- **Carried forward:** U2 gets the is-open rule, NFC text search and the named tests for AC1.1.1, AC1.4.7 and AC1.5.1; U6 gets the full seed (AC1.1.2). Written into `unit-of-work.md`.
