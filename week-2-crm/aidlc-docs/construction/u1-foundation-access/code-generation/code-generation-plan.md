# Code Generation Plan: U1 Foundation and access

BMAD agent: Developer (aidlc-developer-agent)
Sources: `unit-of-work.md` (U1), `stories.md` (US1.1 to US1.6), `functional-spec.md`, `rules.md`, `entities.md`, `contract-summary.md` (C1, C6, C9; OpenAPI for `/auth/login` and `/auth/logout`), `performance-design.md`, `security-design.md`, `infrastructure-specification.md`, team Testing Posture (test-after).

## Summary

- Builds: the Django project, Accounts (login, logout, role and owner checks), `domain_shared`, the seed command, the base screen, and the local run and test tooling.
- Touches: the workspace root (project code, `Makefile`, `Dockerfile`, `.dockerignore`, `compose.yaml`, `.env.example`, `e2e/`, `tests/`).
- Tests: about 40 named tests (unit, API, screen and end-to-end), one per criterion and edge case of US1.1 to US1.6.
- Adds: 1 data-model element no requirement names, the framework session table; see Assumptions.

## Assumptions

- The framework session table (`django_session`) is created by the framework's own migrations. Login needs a server session (BR1.1, security S1.4). Its step is step 3.2.

## Plan

Implementation follows the team Testing Contract (test-after): implement each layer, then write and run its tests before the next layer counts as done.

### Step 1: Project structure and production configuration skeleton

- [x] 1.1 Create the Django project and the Accounts app skeleton (BR1.1 to BR1.5; US1.2, US1.3).
- [x] 1.2 Settings read every value from the environment; secure cookie flag from the environment; logging config with the secret filter (S1.4, S1.6; US1.6 AC5).
- [x] 1.3 Bootstrap the test runner: pytest with pytest-django and pytest-cov, and Vitest with coverage-v8 for the screen; record the exact unit-scoped command (US1.6 AC1 to AC3).

### Step 2: Data model and database (implement, then test)

- [x] 2.1 `AppUser` model: email (unique), password hash, role (MANAGER or SALESPERSON), full name (entities.md; BR1.1, BR1.2; US1.2 AC1, AC4).
- [x] 2.2 Initial migration for `AppUser`; migrations are the only schema path (BR1.12; US1.1 AC4).
- [x] 2.3 Seed command: loads one manager and several salespeople only when no user exists (BR1.12; US1.1 AC3).
- [x] 2.4 Tests for 2.1 to 2.3: role is one of two values (US1.2 AC1); password stored as a hash (US1.2 AC4); seed loads once and adds nothing on a second run (US1.1 AC3).

### Step 3: Repository and data access

- [x] 3.1 Accounts lookup by email, and the role and owner check functions `require_role` and `require_owner` (contract C6; BR1.4, BR1.5; US1.3 AC1 to AC5).
- [x] 3.2 Session storage uses the framework session table (security S1.4).
- [x] 3.3 Tests: lookup of an existing and a missing email; role check refuses the wrong role with 403; ownership check refuses another user's record with 404; order 401, 403, 404 (US1.3 AC1 to AC4).

### Step 4: Business logic

- [x] 4.1 Login rule: correct email and password start a session with the user's one role; anything else is refused with the same message (BR1.1; US1.2 AC1, AC2).
- [x] 4.2 Protected routes refuse a request with no session with 401 (BR1.3; US1.2 AC3).
- [x] 4.3 `domain_shared`: `dhaka_now` (UTC+6), `normalize_minute` (seconds set to zero), and the lock helper signatures without a body yet (BR1.9, BR1.10; contract C9).
- [x] 4.4 Tests (unit, no database and no network): the login rule; the 401 and no-session rule; Dhaka time is UTC+6 and seconds are removed (BR1.9, BR1.10).

### Step 5: API and endpoints

- [x] 5.1 `POST /api/auth/login` (C1): 200 signed in; 401 wrong or missing credentials; 422 naming a malformed field (BR1.6; US1.2, US1.4).
- [x] 5.2 `POST /api/auth/logout` (C1): 204 signed out; 401 when not signed in (US1.2 AC3).
- [x] 5.3 Error handler: one ErrorBody shape; 422 names each bad field; 409 carries conflicts; unexpected errors return a generic 500 with no stack trace (BR1.7; S1.8; US1.4 AC1, AC2, AC4).
- [x] 5.4 Request validation on every input: unknown fields ignored; nothing saved on a bad field (S1.9; US1.4 AC3).
- [x] 5.5 API tests: each endpoint once with good input and once with bad input, checking the status code and body (US1.4 AC5); forced-error test returns generic 500 (US1.4 AC4).

### Step 6: Frontend behaviour (screen)

- [x] 6.1 Login page and main layout: plain labels, keyboard order, single column at 375 px (BR1.13; US1.5 AC1 to AC3).
- [x] 6.2 Names and text shown exactly as entered, including Bangla (BR1.14; US1.5 AC4, AC5).
- [x] 6.3 Screen tests: the login form renders with labels and no decorative text (US1.5 AC3); the keyboard-only login reaches the main layout (US1.5 AC1); a 375 px layout check (US1.5 AC2).
- [x] 6.4 End-to-end tests in `e2e/`: log in with a role and reach a main page using the keyboard at 375 px; the config starts the application it tests (US1.5 AC1, AC2; US1.2 AC1).

### Step 7: Environment and build configuration

- [x] 7.1 `.env.example` lists every setting with fake values; `.env` is never committed (S1.7; BR1.11; US1.6 AC4).
- [x] 7.2 `Dockerfile` for the application and `.dockerignore` (covers `.git` and `.env`) (team Deployment).
- [x] 7.3 `compose.yaml`: database (health check) and application (waits for the database; migrations and seed at start) (R1.1 to R1.3; US1.1 AC1 to AC4).
- [x] 7.4 Root `Makefile` with `install`, `test`, `lint`, `audit`; `install` copies `.env.example` when `.env` is missing; `test` writes API and web coverage reports (US1.1 AC2; US1.6 AC1 to AC3; O1.4).
- [x] 7.5 Lint configuration: Ruff, djLint, ESLint; no rule switched off (team Code Style).
- [x] 7.6 Lock files for Python and JavaScript are generated and committed when dependencies are first installed (team Code Style; tech-stack-decisions.md pinning rule).

### Step 8: Documentation and traceability

- [x] 8.1 Inline docstrings only where a rule needs a reason (team Code Style); no README or LICENSE change (the person's files).
- [x] 8.2 `code-summary.md` and `traceability.json` written after the build.

## Story-to-step traceability

| Story | Steps |
|---|---|
| US1.1 Run locally from a fresh clone | 2.2, 2.3, 7.3, 7.4 |
| US1.2 Log in with a role | 1.1, 2.1, 4.1, 4.2, 5.1, 5.2, 6.4 |
| US1.3 Enforce role and ownership | 3.1, 3.3 |
| US1.4 Reject bad input | 5.3, 5.4, 5.5 |
| US1.5 Keyboard, 375 px, Bangla or English | 6.1, 6.2, 6.3, 6.4 |
| US1.6 Coverage, secrets | 1.3, 7.1, 7.4 |

## Testing Contract

```json
{
  "version": 1,
  "methodology": "test-after",
  "source": "team",
  "ordering": "implement each applicable testable layer (database, API, screen), then write and run that layer's tests before the next layer is treated as done.",
  "scope": "classic",
  "test_strategy": "standard",
  "project_type": "greenfield",
  "applicable_notes": [
    {
      "layer": "org",
      "text": "We treat tests as a first-class deliverable in every Bolt. The specific\nmethodology (TDD, BDD, ATDD, or classic test-after) is affirmed at\npractices-discovery and recorded in `team.md` under this heading with explicit\n`Methodology` and `Ordering` fields; Code Generation resolves those fields\nindependently from coverage, tooling, and scope notes.\n\nWhen no posture has been affirmed, our default per scope is:\n- **Methodology**: test-after\n- **Ordering**: implement each applicable testable layer, then write and run\n  that layer's tests.\n- `mvp`, `enterprise`, `feature`, `infra` add an 80% line-coverage\n  floor and CI execution before merge.\n- `bugfix`, `security-patch` add a targeted regression for the specific\n  bug/vulnerability and require the existing suite to remain green.\n- `express` uses the Minimal strategy: requirement-driven unit tests (one per\n  requirement, with a happy-path floor per component); existing tests remain\n  green.\n- `poc`, `refactor`, `workshop`, `classic` add no extra new-test floor and require the\n  existing suite to remain green.\n\nThe active `Test Strategy` still applies in every scope and determines test\nvolume/types. Scope floors are additive; they never reduce or replace the\nselected strategy.\n\nBuild and Test verifies defined coverage floors and affirmed quality targets;\nthey may not be weakened to make a step pass.\n\nAffirm a stricter posture in `team.md` if the team commits to one."
    },
    {
      "layer": "team",
      "text": "- **Methodology**: test-after\n- **Methodology evidence**: approved decision, preserved\n- **Ordering**: implement each applicable testable layer (database, API, screen),\n  then write and run that layer's tests before the next layer is treated as done.\n- **Acceptance criteria and edge cases**: every acceptance criterion and every edge\n  case has at least one test, and the test is named after the criterion or case\n  (for example `rejects reassignment by a non-manager`).\n- **Unit tests**: cover each business rule in the code, away from the database and\n  the network (no real database and no real network calls in unit tests).\n- **API tests**: call each endpoint once with good input and once with bad input,\n  and check the status code and the response body (for example 201 for a valid\n  create; 422 naming the bad field for an invalid one; 401, 403 or 404 where the\n  rule applies).\n- **UI tests**: the project has a simple screen, so the main flows (for example\n  record a call, see it in Today) run in a real browser. They live in their own\n  folder (for example `e2e/`), and their config starts the app they test.\n- **Coverage thresholds** (per part, from the assignment's example in\n  `common-instructions.md`, Test item 8): API at least 80% line coverage; web at\n  least 65% line coverage. Each is measured and reported per part by the test\n  command. The thresholds are not lowered to make a step pass.\n- **Coverage report**: the test command writes a coverage report for each part\n  (API, web, and e2e where it measures coverage).\n- **Test folders**: tests are kept in their own folders (for example `tests/unit`,\n  `tests/api`, `e2e/`), with their config, fixtures and test data committed.\n- **Regression**: the full test command runs every test and is run before each push.\n  Every bug fixed gets a test that would have caught it. The existing suite stays green.\n- **Hand-in gate**: every test passes and the linter reports no errors before work is\n  handed in. No test that always passes (for example `assert True`) counts as a test."
    }
  ],
  "obligations": {
    "strategy": "standard",
    "strategy_volume": [
      "Five to eight tests per component.",
      "Unit tests plus integration tests for key boundaries.",
      "Add E2E, performance, or security tests when requirements demand them."
    ],
    "scope_floor": [
      "Keep the existing test suite green.",
      "This scope adds no extra new-test floor beyond the selected test strategy."
    ],
    "combination_rule": "Apply every selected-strategy obligation and every scope-floor obligation; neither replaces the other, and a targeted scope regression may add the narrowest necessary test type beyond the strategy default."
  },
  "plan_profile": {
    "methodology": "test-after",
    "runner_step": "Bootstrap the minimal test runner/configuration and record the exact unit-scoped command.",
    "runner_ready_before_first_test": true,
    "testable_layers": [
      "Data model / database behavior",
      "Repository / data access",
      "Business logic",
      "API / endpoint",
      "Frontend behavior"
    ],
    "steps": [
      "Project structure and production configuration skeleton.",
      "Bootstrap the minimal test runner/configuration and record the exact unit-scoped command.",
      "Data model / database behavior - implement.",
      "Data model / database behavior - write and run its tests after implementation.",
      "Repository / data access - implement.",
      "Repository / data access - write and run its tests after implementation.",
      "Business logic - implement.",
      "Business logic - write and run its tests after implementation.",
      "API / endpoint - implement.",
      "API / endpoint - write and run its tests after implementation.",
      "Frontend behavior - implement.",
      "Frontend behavior - write and run its tests after implementation.",
      "Environment/build configuration.",
      "Documentation and traceability."
    ]
  },
  "input_sha256": "sha256:60cfe3697b4aba15e2d33c79ef37147c236ce6c04a450659ad1e8ac80bbb9575",
  "contract_sha256": "sha256:c25c6b3b012ff55b4eb2038b74c5ad22abe737273ef963dfcbcba5b1471be90d"
}
```
