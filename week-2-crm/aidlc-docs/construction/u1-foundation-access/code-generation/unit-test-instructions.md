# Unit Test Instructions: U1 Foundation and access

BMAD agent: Developer (aidlc-developer-agent)
Sources: `code-generation-plan.md`, team Testing Posture (test-after; every acceptance criterion and edge case has a named test; unit tests use no database and no network), `security-design.md`, `reliability-design.md`.

## Commands

| Purpose | Command | Notes |
|---|---|---|
| Install | `make install` | Copies `.env.example` to `.env` when missing; installs locked dependencies |
| All tests | `make test` | Runs the API tests (pytest), unit tests, screen tests (Vitest) and end-to-end tests (Playwright); writes coverage reports for the API (floor 80%) and the web screen (floor 65%) |
| Unit-scoped (U1) | `make test-u1` | The same suite restricted to U1 paths; this is the unit-scoped command recorded for Build and Test |
| Lint | `make lint` | Ruff, djLint, ESLint; must report no errors |
| Audit | `make audit` | pip-audit and npm audit |

## Test layout

| Folder | Layer | Rule |
|---|---|---|
| `tests/unit/` | Business rules, `domain_shared`, permission checks | No database, no network |
| `tests/api/` | Each endpoint: one good and one bad input, status and body checked | Uses the test database |
| `tests/screen/` | Vitest tests for the login form and layout | No browser |
| `e2e/` | Playwright: keyboard login at 375 px | Its own config starts the application |

## Criterion to test map (named after the criterion)

| Criterion | Test name | Layer |
|---|---|---|
| AC1.1.3 | seed data is present on first start | api |
| AC1.1.4 | schema is created or updated by migrations only | api |
| AC1.2.1 | signed in with exactly one role | api |
| AC1.2.2 | wrong password returns 401 and stays signed out | api |
| AC1.2.3 | no credentials on a protected route returns 401 | api |
| AC1.2.4 | password stored as a hash | api |
| AC1.2.5 | logs hold no password or token | api |
| AC1.3.1 | another salesperson's record returns 404 | api |
| AC1.3.2 | manager returns any record | api |
| AC1.3.3 | salesperson calling a manager-only action returns 403 | api |
| AC1.3.4 | manager calling a salesperson-only action returns 403 | api |
| AC1.3.5 | ownership checked on the server, not the screen | unit |
| AC1.4.1 | missing or invalid field returns 422 naming each field | api |
| AC1.4.2 | conflicting request returns 409 with a clear message | api |
| AC1.4.3 | every input checked on the server | api |
| AC1.4.4 | unexpected error returns no stack trace | api |
| AC1.4.5 | one good and one bad input per endpoint | api |
| AC1.5.1 | login page usable from the keyboard alone | e2e |
| AC1.5.2 | main page readable at 375 px wide | e2e |
| AC1.5.3 | labels are plain text | screen |
| AC1.5.4 | Bangla name shown unchanged | screen |
| AC1.5.5 | Bangla and English note found by search, as written (AC1.5.5, NFR8) | API; unit |
| AC1.6.1 | API coverage report written | unit (test command) |
| AC1.6.2 | API line coverage at least 80% | unit (test command) |
| AC1.6.3 | web line coverage at least 65% | unit (test command) |
| AC1.6.4 | no secret committed; `.env.example` has fake values | unit |
| AC1.6.5 | logs hold no personal data | api |

Edge cases with their own named tests: salted hash check (S1.1); the 401 message is the same for a wrong password and an unknown email (S1.2); Dhaka time is UTC+6 with seconds removed (BR1.9, BR1.10); seed adds nothing on a second run (R1.3); a request with a bad field saves nothing (S1.9).

## Expectations

- Every test passes and the linter reports no errors before hand-in.
- No test that always passes (for example `assert True`).
- No coverage threshold is lowered to make a step pass.
