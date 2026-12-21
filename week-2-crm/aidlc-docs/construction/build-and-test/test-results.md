# Test Results (Build and Test)

All commands below were run in this stage on the working tree of the `feature/week-2-crm` branch. Exit codes are from the run shown. No command modified development data.

| # | Command or check | Exit | Result |
|---|---|---|---|
| 1 | `make test` (final run after the AC3.6.5 test was added) | 0 | API, unit and database: 383 passed. API line coverage 95.47% (floor 80%). Vitest: 49 passed, web line coverage 91.61% (floor 65%). Playwright (Chromium, 375 px): 11 passed. |
| 2 | `make test` (first run in this QA pass) | 2 | One E2E failure: worklist spec planned a follow-up into an occupied slot (409). Cause: repeat runs on one day shared one date with 60 minute choices. Fixed in the test data only (random far-future day); re-run passed. |
| 3 | `make lint` | 0 | Ruff check and format, djLint lint and check, ESLint: no errors. |
| 4 | `make audit` (run earlier in this QA pass; no dependency change since) | 0 | pip-audit: no known vulnerabilities. npm audit: 0 vulnerabilities. |
| 5 | OpenAPI: `manage.py spectacular --validate --fail-on-warn --file docs/api/openapi.yaml` | 0 | Valid. A fresh export matches the committed `docs/api/openapi.yaml`. |
| 6 | Fresh-clone Docker check (isolated copy of the tree without `.git`, with `.env` from `.env.example` and fake values; Compose project `crm-verify`; ports 18080 and 15436) | 0 | `docker compose up --build -d` built the application image and started `database` (PostgreSQL 17, healthy) and `application` (healthy). Migrations ran; seed loaded 1 manager, 3 salespeople and 6 sample leads. `GET /login/` returned 200; `GET /api/worklist` without a session returned 401. |
| 7 | Teardown of check 6: `docker compose -p crm-verify down -v` | 0 | Removed only the `crm-verify` containers, network and volume. The development database container (`crm-database-1`, port 5436) and volume `crm_pgdata` were not touched. The isolated copy was deleted. |
| 8 | `sensor-traceability` for `functional-design`, `nfr-requirements`, `nfr-design`, `infrastructure-design`, `code-generation` (each unit) | 0 | All pass after the fixes recorded in CONTEXT.md (Response 76). U1 re-checked after the AC1.5.5 removal: pass. |
| 9 | `sensor-traceability --stage build-and-test` (re-run after the search change) | 0 | Pass; 169 elements traced; none uncovered. See cross-unit-traceability.md. |
| 10 | `docker compose config` (port binding check; no containers started) | 0 | `application` port published on `host_ip: 127.0.0.1`, port 8000. |
| 11 | Search regression (option A): `make test` after the search change and the test slot fix | 0 | API, unit and database: 398 passed; API line coverage 95.47% (floor 80%). Vitest: 49 passed, web 91.61%. Playwright: 11 passed. |
| 12 | `make lint` after the search change (template reformatted with djlint) | 0 | No errors (Ruff, djLint lint and check, ESLint). |
| 13 | `make audit` | 0 | pip-audit: no known vulnerabilities. npm: 0 vulnerabilities. |
| 14 | OpenAPI export and validation after the `q` parameter was added | 0 | `spectacular --validate --fail-on-warn` exit 0; `docs/api/openapi.yaml` regenerated. |

| 15 | Search browser journey added (e2e/search.spec.mjs): `npx playwright test --config e2e/playwright.config.mjs e2e/search.spec.mjs` | 0 | 1 passed (Chromium, 375 px): manager creates a lead with a Bangla name, searches the full name in the search box by keyboard, and one matching lead is listed. |
| 16 | `make test` after the E2E addition | 0 | API, unit and database: 398 passed, API coverage 95.47%. Vitest 49 passed, web 91.61%. Playwright 12 passed. |
| 17 | `make lint` and `make audit` after the E2E addition and the .gitignore change | 0 | Lint: no errors. Audit: 0 vulnerabilities. |

## Earlier failures in this pass
- Check 11, first attempt: one test reused a follow-up slot already taken by another test (test data only); fixed with a fresh slot per note.
- Lint, first attempt: djLint flagged an internal link (fixed with the url tag) and a line wrap (reformatted).

## Not run (and why)
- `make install` and `make test` on a truly fresh clone (AC1.1.2). The isolated copy in check 6 ran Compose only; host-side `make install` was not run there. Requires the user's approval to install host dependencies again, or a manual run.
- A tracked-file scan for committed secrets (NFR11). It needs `git ls-files`, which is a Git operation this QA pass did not run. See the manual command request in build-and-test-summary.md.

## Failures
- No command failed in the final runs.
- No test was skipped or weakened. Coverage floors were not changed.
- Target failure (not a command failure): NFR8 search clause has no implementation (see the summary).
