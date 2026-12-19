# Unit Test Instructions: U2 Leads and assignment

BMAD agent: Developer (aidlc-developer-agent)
Sources: `code-generation-plan.md`, team Testing Posture (test-after; every acceptance criterion and edge case has a named test; unit tests use no database and no network), `security-design.md`, `reliability-design.md`.

## Commands

| Purpose | Command | Notes |
|---|---|---|
| Install | `make install` | Copies `.env.example` to `.env` when missing; installs locked dependencies |
| Unit-scoped (U2) | `make test-u2` | Runs only the U2 test files: pytest on `tests/unit/test_lead_rules.py`, `tests/api/test_lead_model.py`, `tests/api/test_leads_api.py` and `tests/api/test_lead_seed.py` with the coverage floor switched off for this partial run, then Vitest on `tests/screen/leads.test.mjs`. This is the unit-scoped command recorded for Build and Test |
| All tests | `make test` | The whole suite, the Playwright end-to-end tests, and the coverage reports for the API (floor 80%) and the web screen (floor 65%) |
| Lint | `make lint` | Ruff, djLint, ESLint; must report no errors |
| Audit | `make audit` | pip-audit and npm audit |

The coverage floors (API 80%, web 65%) are measured on the full suite by `make test`, not by `make test-u2`; a unit-scoped run is not judged on the whole-project floor, and no threshold is lowered.

## Test layout

| Folder | Layer | Rule |
|---|---|---|
| `tests/unit/` | Lead rules: owner is a salesperson, no same-owner reassignment, name checks | No database, no network |
| `tests/api/` | Lead and event models, seed, each endpoint once with good and once with bad input, concurrency | Uses the Compose test database |
| `tests/screen/` | Vitest tests for the create form and the reassign control | No browser |
| `e2e/` | Playwright: manager creates and reassigns a lead; salesperson sees own leads | Its own config starts the application |

## Criterion to test map (named after the criterion)

| Criterion | Test name | Layer |
|---|---|---|
| AC2.1.1 | manager creates a lead with one salesperson as owner | api |
| AC2.1.2 | a lead keeps exactly one owner | unit, database |
| AC2.1.3 | lead without an owner returns 422 naming assignee | api |
| AC2.1.4 | creation is recorded in history with the manager and the time | api |
| AC2.1.5 | lead shows the owner's name | api, e2e |
| AC2.2.1 | salesperson creating a lead returns 403 | api |
| AC2.2.2 | refused creation leaves the lead list unchanged | api |
| AC2.2.3 | salesperson is not offered the create form | screen, e2e |
| AC2.2.4 | the 403 body names the refusal and has no stack trace | api |
| AC2.2.5 | salesperson gets 403 for good and for bad create input | api |
| AC2.3.1 | reassignment stores the new owner and records it in history | api, e2e |
| AC2.3.2 | reassignment to the current owner returns 422 naming assignee | unit, api |
| AC2.3.3 | lead with no Planned follow-ups reassigns | api |
| AC2.3.4 | reassignment to a manager is refused | unit, api |
| AC2.3.5 | two reassignments of one lead give one change and the second sees the new owner | api |
| AC2.4.1 | salesperson sees only own leads | api, e2e |
| AC2.4.2 | manager sees all leads | api |
| AC2.4.3 | another salesperson's lead returns 404 | api |
| AC2.4.4 | a lead reassigned to me appears in my list | api |
| AC2.4.5 | a lead reassigned away from me leaves my list | api |

Edge cases with their own named tests: a blank or 201-character name returns 422 naming name (BR2.5); a bad or past-the-end `page` returns 422 or an empty page (BR2.14); with 120 leads page 1 has 50, page 3 has 20, in the same order every time (P2.1); a refused reassignment writes no event (R2.2); a failure while writing the event leaves no lead (R2.1); the seed adds nothing on a second run (R2.5); a Bangla name is stored and returned as entered (R2.8); logs hold no lead name (S2.4); a signed-in POST without the CSRF token is refused (S2.7); an unexpected error returns a generic 500 (R2.6); the unit-scoped command `make test-u2` exits 0.

## Expectations

- Every test passes and the linter reports no errors before hand-in.
- No test that always passes (for example `assert True`).
- No coverage threshold is lowered to make a step pass.
