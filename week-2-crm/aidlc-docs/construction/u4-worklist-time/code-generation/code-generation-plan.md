# Code Generation Plan: U4 Worklist and time

BMAD agent: Developer (aidlc-developer-agent)
Sources: `unit-of-work.md` (U4), `stories.md` (US4.1 to US4.4), `functional-spec.md`, `rules.md` (BR4.1 to BR4.12), `entities.md`, `contract-summary.md` (C3 follow-up response; the worklist route), `performance-design.md`, `security-design.md`, `reliability-design.md`, `infrastructure-specification.md`, team Testing Posture (test-after).

## Summary

- Builds: the worklist service (caller's PLANNED rows, grouped into Overdue, Today and Upcoming by Dhaka day, sorted by scheduled time then id, paged 50 per group), the worklist API (`GET /api/worklist`), the worklist screen (three sections, Done, Cancel and Reschedule on each row, plain text for empty groups), and the Dhaka label on every shown time.
- Touches: `followups/` (worklist service, views, serializers, pages), `domain_shared/time_core.py` (Dhaka day as a UTC range, label helper), `crm/urls.py`, `templates/followups/worklist.html`, `static/js/crm-screen.js`, `Makefile` (`test-u4`), `docs/api/openapi.yaml`, `README.md`, `tests/`, `e2e/`.
- No migration, no table, no index (R4.5). No Compose change.
- Tests: one named test per criterion and edge case of US4.1 to US4.4, plus the NFR tests in `nfr-requirements/`.

## Carried notes from the reviews (non-blocking)

- Overdue and Upcoming are open-ended; the three bounds are stated in the code and the test names: Overdue is UTC before D-1 18:00, Today is UTC from D-1 18:00 up to D 18:00, Upcoming is UTC from D 18:00 (performance-design P4.1 note).
- No per-group total is shown; each group shows its page and its count on that page (functional-design minor 1).
- The worklist error table includes a reschedule clash (409) from the U3 rule set: a reschedule that clashes with another PLANNED row for the same owner, Dhaka date and minute returns 409 (functional-design minor 2).
- The Dhaka day is applied as UTC range filters in the query, so only one page per group is loaded (functional-design minor 3).
- R4.5 covers the migration check only; the Compose and Makefile part of NFR5 is covered by stating that U4 changes no Compose or Makefile target (NFR requirements minor).

## Plan

Implementation follows the team Testing Contract (test-after): implement each layer, then write and run its tests before the next layer counts as done.

### Step 1: Project structure and configuration skeleton

- [x] 1.1 Add the worklist route `GET /api/worklist` and the page route `/worklist/` under the existing `followups` app (contract C3; the worklist route).
- [x] 1.2 Add the `make test-u4` target: pytest on the U4 test files and Vitest on the worklist screen test (`unit-test-instructions.md`).

### Step 2: Data model and database

- [x] 2.1 No model, migration or index. Test: `makemigrations --check` reports no change (R4.5).

### Step 3: Time helpers (domain_shared)

- [x] 3.1 `dhaka_day_bounds(day)` in `domain_shared/time_core.py`: the UTC range of a Dhaka day (D-1 18:00 up to D 18:00 UTC), and `dhaka_today()` read on each call (BR4.2, BR4.3; R4.1, R4.2).
- [x] 3.2 Label helper: a Dhaka display string with the label "Dhaka time" (BR4.10; AC4.3.2).
- [x] 3.3 Unit tests with no database: 17:30 UTC on 18 December shows 23:30 on 18 December; 18:00 UTC on 18 December falls on 19 December; 23:59 and 00:00 Dhaka give different days (AC4.2.1, AC4.2.2, AC4.3.1, AC4.2.4).

### Step 4: Business logic (worklist service)

- [x] 4.1 Worklist service: filter the caller's PLANNED rows, classify each by Dhaka day against the current Dhaka date, sort by scheduled time then id, and return one page of 50 per group (BR4.1, BR4.2, BR4.5, BR4.6; AC4.1.1 to AC4.1.3, AC4.4.1 to AC4.4.5).
- [x] 4.2 Overdue, Today and Upcoming are each one query with the UTC range of their Dhaka day as a bound, so only the page is loaded (BR4.2; SC4.1).
- [x] 4.3 Unit tests for the grouping on plain values: Overdue, Today, Upcoming, Done and Cancelled excluded, weekend day has no special rule (AC4.1.2, AC4.2.5).

### Step 5: API and endpoints

- [x] 5.1 Serializer for the worklist response: three groups, each with `results`, `page`, `page_size`; `scheduled_dhaka` and the lead name on each row (contract C3).
- [x] 5.2 `GET /api/worklist`: order 401, 403 (manager), then the `page` check (422 naming `page`), then the query; 200 with an empty `results` list past the last page (BR4.7, BR4.6; S4.1, S4.2).
- [x] 5.3 API tests, each once with good input and once with bad input: `page=0` and `page=abc` give 422 naming `page`; a manager gets 403; another salesperson's row is absent (AC4.1.3); an empty group returns an empty list (AC4.1.4); the worklist writes no row and no event (BR4.11; S4.3); 120 Overdue rows give 50, then 50, then 20 on page 3 in the same order (AC4.4.1, AC4.4.2, AC4.4.3); page past the last returns empty (AC4.4.4); no `page` gives page 1 (AC4.4.5).
- [x] 5.4 API tests for the actions from the worklist: Done, Cancel and Reschedule call the U3 services unchanged (AC4.1.5); a reschedule to a past time gives 422 naming `scheduled_at`; a reschedule that clashes gives 409 (functional-design minor 2).
- [x] 5.5 Update `docs/api/openapi.yaml` for the worklist route and validate it with `manage.py spectacular --validate --fail-on-warn`.

### Step 6: Frontend behaviour (screen)

- [x] 6.1 Template `templates/followups/worklist.html`: three sections in order (Overdue, Today, Upcoming), each with a heading and the count on its page; rows show the lead name, kind, time in Dhaka time labelled "Dhaka time", and the controls (AC4.1.1, AC4.2.1, AC4.3.2).
- [x] 6.2 Empty section shows the plain text message (AC4.1.4; BR4.12).
- [x] 6.3 Alpine controls for Done, Cancel and Reschedule on each row, reusing the U3 controller; single column at 375 px; keyboard order follows the rows (P4.2; NFR9.1).
- [x] 6.4 Screen tests (Vitest): the three section headings appear in order; the empty message shows for an empty group; a manager has no worklist link.
- [x] 6.5 End-to-end tests in `e2e/`: the salesperson opens the worklist and reschedules, marks Done and cancels a row by keyboard at 375 px; the empty message shows when no row is open.

### Step 7: Environment and build configuration

- [x] 7.1 `Makefile`: `make test`, `make lint`, `make audit` keep passing; coverage floors stay API 80% and web 65% (O4.2).
- [x] 7.2 `compose.yaml`: no change (NFR5; infrastructure-specification.md).

### Step 8: Documentation and traceability

- [x] 8.1 Update `README.md` (the worklist screen and its Dhaka rules) and `docs/api/openapi.yaml`.
- [x] 8.2 `traceability.json` maps every AC4.x.y and NFR sub-ID of this unit to an implementation or test file; `source-manifest.json` lists the application source paths this unit writes.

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
