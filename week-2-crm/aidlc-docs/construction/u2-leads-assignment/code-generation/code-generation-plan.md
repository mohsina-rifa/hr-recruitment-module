# Code Generation Plan: U2 Leads and assignment

BMAD agent: Developer (aidlc-developer-agent)
Sources: `unit-of-work.md` (U2), `stories.md` (US2.1 to US2.4), `functional-spec.md`, `rules.md` (BR2.1 to BR2.14), `entities.md`, `contract-summary.md` (C2, C6, C8, C9; the `/leads` routes), `performance-design.md`, `security-design.md`, `reliability-design.md`, `infrastructure-specification.md`, team Testing Posture (test-after).

## Summary

- Builds: the Leads component (create, list, detail, reassign of the lead only), the History table and its write service (events CREATED and REASSIGNED), the `lock_lead` body, the shared paging helper, the owner-choice route, the lead screens (create for managers, list by role, detail with reassign), and sample leads.
- Touches: new apps `leads/` and `history/`, `domain_shared/locks.py`, `crm/` (settings, urls, paging), `templates/leads/`, `static/js/`, `compose.yaml` (start command), `Makefile` (`test-u2`), `docs/api/openapi.yaml`, `README.md`, `tests/`, `e2e/`.
- Tests: about 50 named tests (unit, database, API, screen and end-to-end), one per criterion and edge case of US2.1 to US2.4.

## Plan

Implementation follows the team Testing Contract (test-after): implement each layer, then write and run its tests before the next layer counts as done. U1 code changes only where a U2 route needs it (URL include, `lock_lead` body, seed hook); no U1 behaviour changes.

### Step 1: Project structure and configuration skeleton

- [x] 1.1 Create the Django apps `leads` and `history`, add them to the installed apps, and include the lead routes under `/api/` (C2).
- [x] 1.2 Add the shared paging helper `crm/paging.py`: page of 50, `page` from 1, 422 naming `page` for a bad value, empty results past the last page (BR2.14; NFR7.1).
- [x] 1.3 Add the `make test-u2` target: pytest on the U2 test files and Vitest on the lead screen test, as recorded in `unit-test-instructions.md` (US2.1 to US2.4).

### Step 2: Data model and database (implement, then test)

- [x] 2.1 `Lead` model: `name` (text, required, at most 200), `owner` (one AppUser, required, protected from deletion), `created_at` (UTC, default now); `id` is the key (entities.md; BR2.3, BR2.5; AC2.1.1, AC2.1.2).
- [x] 2.2 `LeadEvent` model: `lead`, `actor` (AppUser), `event_type` (CREATED, PLANNED, RESCHEDULED, DONE, CANCELLED, REASSIGNED), `detail` (JSON, default empty), `occurred_at` (UTC, default now); ordered by `occurred_at`, `id` (entities.md; BR2.6; AC2.1.4, AC2.3.1).
- [x] 2.3 Migrations for both models; migrations are the only schema path (R2.4; NFR5.1).
- [x] 2.4 Seed command `seed_leads`: loads a few made-up sample leads owned by the seed salespeople, only when no lead exists (R2.5; S2.5).
- [x] 2.5 Database tests for 2.1 to 2.4: a lead stores exactly one owner (AC2.1.2); an event row stores actor, type, detail and time (AC2.1.4); the seed adds nothing on a second run (R2.5); a Bangla name is stored as entered (R2.8).

### Step 3: Repository and data access

- [x] 3.1 Lead queries: all leads for a manager, own leads for a salesperson, ordered by id; lead by id with its owner's name (BR2.12, BR2.13, BR2.7; AC2.4.1, AC2.4.2, AC2.4.4, AC2.4.5, AC2.1.5).
- [x] 3.2 `lock_lead(lead_id)` body in `domain_shared/locks.py`: lock the lead row with `select_for_update` inside the caller's transaction (contract C9; BR2.11; R2.3).
- [x] 3.3 Tests: a salesperson query returns only own leads; a reassigned lead moves between the two lists (AC2.4.4, AC2.4.5); `lock_lead` locks the row inside a transaction.

### Step 4: Business logic

- [x] 4.1 `history.write_event(lead_id, actor_id, event_type, detail)`: insert one event inside the caller's transaction; no update or delete path (contract C8; BR2.6; AC2.1.4).
- [x] 4.2 `leads.services.create_lead(manager, name, assignee_id)`: validate the owner is an existing salesperson, then in one transaction save the lead and write CREATED (BR2.3 to BR2.6; AC2.1.1 to AC2.1.4, R2.1).
- [x] 4.3 `leads.services.reassign_lead(manager, lead_id, assignee_id)`: in one transaction lock the lead row, refuse the current owner or a non-salesperson, store the new owner and write REASSIGNED with from and to; move no follow-ups (U3 extends this single path) (BR2.9 to BR2.11; AC2.3.1 to AC2.3.5, R2.2, R2.3).
- [x] 4.4 Unit tests with no database and no network (the owner rule, the same-owner rule and the validation functions run on plain values): rejects an assignee that is a manager; rejects reassignment to the current owner; rejects a blank or too long name; keeps exactly one owner (BR2.3 to BR2.5, BR2.9; AC2.1.2, AC2.3.2, AC2.3.4).

### Step 5: API and endpoints

- [x] 5.1 Serializers: `LeadIn` (name, assignee), `ReassignIn` (assignee), `Lead` response with the read-only `owner_name` added to the contract's Lead fields (contract schemas; BR2.7; AC2.1.5).
- [x] 5.2 `GET /api/leads` (paged, role filtered) and `GET /api/leads/{id}` (404 for another salesperson's lead) (C2; BR2.12 to BR2.14; AC2.4.1 to AC2.4.5).
- [x] 5.3 `POST /api/leads`: the role check runs before any input is read (403 for a salesperson, good or bad input); 422 naming `name` or `assignee`; 201 on success (BR2.1, BR2.3 to BR2.5; AC2.1.1, AC2.1.3, AC2.2.1, AC2.2.2, AC2.2.4, AC2.2.5).
- [x] 5.4 `POST /api/leads/{id}/reassign`: 401, 403, 404, then the lock, then 422 or 200 (BR2.8 to BR2.11; AC2.3.1 to AC2.3.5).
- [x] 5.5 `GET /api/salespeople` (manager only): the owner choices, salespeople only (contract C2; supports AC2.1.1).
- [x] 5.6 API tests: each endpoint once with good input and once with bad input, status code and body checked (US2.2 AC5); a salesperson on create and reassign gets 403 and the lead list is unchanged (AC2.2.1, AC2.2.2); two concurrent reassignments give one change and the second sees the new owner (AC2.3.5); a refused reassignment writes no event (AC2.3.2); a signed-in POST without the CSRF token is refused (S2.7); logs hold no lead name (S2.4); an unexpected error returns a generic 500 and the next request works (R2.6).
- [x] 5.7 Export the schema to `docs/api/openapi.yaml` and validate it (contract section 8).

### Step 6: Frontend behaviour (screen)

- [x] 6.1 Templates: lead list (owner name shown), lead create form (manager only), lead detail with the reassign control (manager only); the nav shows the create link to a manager only (BR2.2; AC2.1.5, AC2.2.3).
- [x] 6.2 Alpine components for the create form and the reassign control; field errors shown beside the field; plain labels, keyboard order, single column at 375 px (US1.5; P2.2).
- [x] 6.3 Screen tests (Vitest): the create form names the bad field from a 422; the reassign control shows the new owner; a salesperson page has no create form (AC2.2.3).
- [x] 6.4 End-to-end tests in `e2e/`: a manager creates a lead and reassigns it using the keyboard at 375 px; a salesperson sees only own leads and no create link (AC2.1.1, AC2.3.1, AC2.4.1, AC2.2.3).

### Step 7: Environment and build configuration

- [x] 7.1 `compose.yaml` start command runs `seed_leads` after `seed_users` (R2.5; infrastructure-specification.md). No other Compose, Dockerfile or `.env.example` change.
- [x] 7.2 `make test`, `make lint` and `make audit` keep passing; coverage floors stay API 80% and web 65% (O2.2).

### Step 8: Documentation and traceability

- [x] 8.1 Update `README.md` (usage for the lead screens and the sample leads) and `docs/api/openapi.yaml` (the five routes).
- [ ] 8.2 `traceability.json` maps every AC2.x.y and NFRx.1 of this unit to an implementation or test file; `source-manifest.json` lists the application source paths this unit writes.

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
