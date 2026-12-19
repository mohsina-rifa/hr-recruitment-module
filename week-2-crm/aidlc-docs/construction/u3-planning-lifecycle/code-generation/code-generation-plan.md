# Code Generation Plan: U3 Follow-up planning and lifecycle

BMAD agent: Developer (aidlc-developer-agent)
Sources: `unit-of-work.md` (U3), `stories.md` (US3.1 to US3.9), `functional-spec.md`, `rules.md` (BR3.1 to BR3.16), `entities.md`, `contract-summary.md` (C3, C7, C8, C9, C10; the follow-up routes), `performance-design.md`, `security-design.md`, `reliability-design.md`, `infrastructure-specification.md`, team Testing Posture (test-after).

## Summary

- Builds: the FollowUp model with its partial unique index on PLANNED rows and its terminal-row trigger; the `lock_planned` helper; plan, Done, cancel and reschedule services; the reassignment move in the Leads reassign transaction; the follow-up list (paged) and the screens for plan, Done, cancel and reschedule; history events for each action.
- Touches: new app `followups/`; `leads/services.py` (reassignment move); `domain_shared/locks.py` (`lock_planned`); `domain_shared/time_core.py` (Dhaka date and minute); `crm/` (urls); `templates/followups/`; `static/js/`; `compose.yaml` (no change expected); `Makefile` (`test-u3`); `docs/api/openapi.yaml`; `README.md`; `tests/`; `e2e/`.
- Tests: one named test per criterion and edge case of US3.1 to US3.9, plus the NFR tests from `nfr-requirements/`.

## Resolution of the open functional-design notes

- Reschedule (functional-spec section 5): the status is re-read under the lock, as BR3.9 requires (step 3 of the plan).
- AC3.5.3 (cancelled follow-ups leave the worklist): built in U4. BR3.8 lists AC3.5.3 in its source line; the cancel service in U3 sets the status that U4 reads.
- Functional-spec section 4: the lock sequence is stated once, in the rules (BR3.5, BR3.7, BR3.8, BR3.12); the 409 status check comes before the 422 field checks at the transaction, as BR3.7 orders it. The duplicate sequence is removed from the spec when the code is written.

## Plan

Implementation follows the team Testing Contract (test-after): implement each layer, then write and run its tests before the next layer counts as done.

### Step 1: Project structure and configuration skeleton

- [x] 1.1 Create the Django app `followups`, add it to the installed apps, and include the follow-up routes under `/api/` (C3).
- [x] 1.2 Add the `make test-u3` target: pytest on the U3 test files and Vitest on the follow-up screen test (`unit-test-instructions.md`).

### Step 2: Data model and database (implement, then test)

- [x] 2.1 `FollowUp` model: `lead`, `owner`, `kind` (CALL, MEETING), `status` (PLANNED, DONE, CANCELLED), `scheduled_at` (UTC, whole minute), `note` (at most 1000 characters), `outcome`, `reason`, `completed_at`, `created_at` (entities.md; BR3.2 to BR3.4).
- [x] 2.2 Migration: partial unique index on (owner, Dhaka date, minute) WHERE status = PLANNED (BR3.5; R3.2).
- [x] 2.3 Migration: trigger that refuses changes to the locked fields of DONE and CANCELLED rows (BR3.10; S3.3).
- [x] 2.4 Database tests: a second PLANNED row in one slot is refused; a direct update of a terminal row is refused; a Bangla note is stored and returned unchanged (R3.7).

### Step 3: Repository and locks

- [x] 3.1 `lock_planned(owner_id, ...)` in `domain_shared/locks.py`: select the owner's PLANNED rows `select_for_update` in ascending id order inside the caller's transaction; raises outside a transaction (BR3.12; SC3.2).
- [x] 3.2 Time helper in `domain_shared/time_core.py`: UTC to Dhaka date and minute; seconds dropped; past-time check at the minute (BR3.16; R3.6).
- [x] 3.3 Tests: lock order is ascending id; a lock on owner A does not block owner B; the Dhaka conversion names 17:30 UTC to 23:30 Dhaka, and 18:00 UTC to the next Dhaka date (R3.6).

### Step 4: Business logic

- [x] 4.1 Plan service: lock the lead, then the owner's PLANNED rows, re-check the clash and the past time, insert, write PLANNED in one transaction (BR3.1 to BR3.6; AC3.1.1 to AC3.1.5, AC3.3.4).
- [x] 4.2 Done and cancel services: lock the lead and the one follow-up row, re-read status, refuse terminal rows with 409, then write DONE or CANCELLED with its history event; cancel and Done keep the original owner (BR3.7, BR3.8, BR3.13, BR3.14; AC3.4.x, AC3.5.x, AC3.6.x).
- [x] 4.3 Reschedule service: lock the lead and the owner's PLANNED rows, re-read status, re-check clash and past time, update, write RESCHEDULED (BR3.9, BR3.10; AC3.5.x).
- [x] 4.4 Reassignment move in `leads/services.py`: lock the lead, then both owners' PLANNED rows in ascending id order; move clash-free rows to the new owner; if any clash, refuse with 409 listing every clash and move nothing (BR3.12; AC3.8.x).
- [x] 4.5 Unit tests with no database and no network: validation of kind, date, time, note length (1000 characters), outcome and reason; the 1000-character boundary; the past-time rule at the minute (BR3.2, BR3.3, BR3.16).

### Step 5: API and endpoints

- [x] 5.1 Serializers for plan, Done, cancel and reschedule input; the follow-up response (contract C3).
- [x] 5.2 `GET /api/leads/{id}/follow-ups` (paged 50, order scheduled time then id; 401, 403, 404) (P3.1; AC3.1.x).
- [x] 5.3 `POST /api/leads/{id}/follow-ups`, `POST .../done`, `POST .../cancel`, `POST .../reschedule`: order 401, 403, 404, lock, then 422 or 409 or success (S3.1, S3.2).
- [x] 5.4 API tests: each endpoint once with good input and once with bad input, status code and body checked; a manager gets 403; another salesperson gets 404; a terminal follow-up gets 409 on Done, cancel and reschedule and changes nothing (AC3.6.1 to AC3.6.3); a reassignment that clashes gets 409 naming every clash (AC3.8.2); a signed-in post without the CSRF token is refused (S3.6); notes are visible only to the owner and managers (S3.4); logs hold no note text (O3.1).
- [x] 5.5 Concurrency tests: two concurrent plans for one slot give one 201 and one 409; a lock held for owner A does not block a plan for owner B (R3.2; SC3.2).
- [x] 5.6 Export the schema to `docs/api/openapi.yaml` and validate it.

### Step 6: Frontend behaviour (screen)

- [x] 6.1 Templates: follow-up list on the lead detail, plan form, Done, cancel and reschedule controls for the owner only (BR3.1; AC3.1.1, AC3.4.1).
- [x] 6.2 Alpine components for the plan form and the Done, cancel and reschedule controls; field errors beside the field; keyboard order; single column at 375 px (P3.2; NFR9.1).
- [x] 6.3 Screen tests (Vitest): the plan form names the bad field from a 422; a manager page has no plan control.
- [x] 6.4 End-to-end tests in `e2e/`: the owner plans, marks Done, cancels and reschedules by keyboard at 375 px; the terminal row shows no action.

### Step 7: Environment and build configuration

- [x] 7.1 `compose.yaml` and `Makefile`: `make test`, `make lint`, `make audit` keep passing; coverage floors stay API 80% and web 65% (O3.2).
- [x] 7.2 Verify the trigger and the index against the Compose database through `make test` (infrastructure-design note).

### Step 8: Documentation and traceability

- [x] 8.1 Update `README.md` (follow-up screens) and `docs/api/openapi.yaml` (the follow-up routes).
- [x] 8.2 `traceability.json` maps every AC3.x.y and NFR sub-ID of this unit to an implementation or test file; `source-manifest.json` lists the application source paths this unit writes.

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
