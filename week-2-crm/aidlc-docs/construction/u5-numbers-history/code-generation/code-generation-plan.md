# Code Generation Plan: U5 Manager numbers and lead history

BMAD agent: Developer (aidlc-developer-agent)
Sources: `unit-of-work.md` (U5), `stories.md` (US5.1 to US5.4 and AC4.3.5), `functional-spec.md`, `rules.md` (BR5.1 to BR5.14), `entities.md`, `contract-summary.md` (C2, C8; the team and history routes), `performance-design.md`, `security-design.md`, `reliability-design.md`, `infrastructure-specification.md`, team Testing Posture (test-after).

## Summary

- Builds: the team service (salesperson list, Overdue count, weekly Done count on read; Dhaka week window), the team API (`GET /api/team`, manager only) and team page, the lead history read (`GET /api/leads/<id>/history`, owner or manager, 404 for another salesperson's or a missing lead) and history screen, the 405 for edit and delete routes, the database append-only triggers on lead_event, and the two corrections.
- Corrections from the earlier reviews, included here:
  1. AC4.3.5: history times are shown in Dhaka time with the "Dhaka time" label (BR5.9; the U4 label helper).
  2. Terminal-row immutability: the follow_up trigger guards `lead_id` on every row and `completed_at` on DONE and CANCELLED rows (BR5.12; U3 review Minor 1).
  3. Unlocked read: the read of `lead_id` in `_lock_and_read` is safe because of BR5.12; the code comment states it (BR5.13; U3 review Minor 2 and the U5 functional review Major).
  4. Repeat-run E2E isolation: each end-to-end run creates its own uniquely named sample data (a run marker) and never resets or truncates the development database. The end-to-end run does not delete other rows.
  5. Traceability findings: the traceability.json files for every stage of U5 name plain file paths as targets; the N/A rows carry a reason; the reverse list covers every rule referenced in the design text.
  6. OpenAPI: the exported file `docs/api/openapi.yaml` is validated with `manage.py spectacular --file docs/api/openapi.yaml --validate --fail-on-warn` after export, and the committed file is the one checked.
  7. Audit sync: `aidlc-docs/audit.md` is refreshed through the supported engine mechanism (the audit history command), not by copying a shard; if the engine's history is too large to write in one step, the sync is recorded as a stated limitation in CONTEXT.md.
  8. Course compliance: the checks in the team.md and project.md Forbidden and Mandated lists are run and recorded in the code summary (no secret, no placeholder line in a business document, no AI co-author, no CI, no hosted deployment, the coverage floors kept, the lock files committed, the tests in their own folders, `_bmad/` and `aidlc-docs/` kept).
- Touches: new app `team/` (or the team module inside `followups/`); `history/views.py`, `history/serializers.py`, `history/urls.py`, `history/pages.py`; `history/migrations/` (trigger migration); `followups/migrations/` (guard migration); `domain_shared/locks.py` (comment only); `domain_shared/time_core.py` (week window); `crm/urls.py`; `templates/team/`, `templates/history/`; `static/js/crm-screen.js`; `Makefile` (`test-u5`); `docs/api/openapi.yaml`; `README.md`; `tests/`; `e2e/`.
- No new feature. No new dependency. No Compose change.

## Carried notes from the reviews (non-blocking, handled in the build)

- The team query count is fixed per page (one query for the salesperson page and one aggregate query for the counts), so the query-count test can hold. The design wording "one count per salesperson" is read as the per-row result, not a per-row query (nfr-design minor 1).
- The week window and the BR5.3 Overdue date both come from the U4 `time_core` Dhaka-day helper (nfr-design minor 2).
- BR5.7 closing wording and the BR5.11 TRUNCATE statement are as stated in `rules.md` (functional-design minor).
- The R5.5 proof is `makemigrations --check` plus the trigger tests, listed in the local checks (infrastructure-design minor).

## Plan

Implementation follows the team Testing Contract (test-after): implement each layer, then write and run its tests before the next layer counts as done.

### Step 1: Project structure and configuration skeleton

- [x] 1.1 Add the team and history routes under the existing apps; include them in `crm/urls.py`.
- [x] 1.2 Add the `make test-u5` target: pytest on the U5 files (database, unit, API) and Vitest on the team and history screen tests.

### Step 2: Data model and database (implement, then test)

- [x] 2.1 Migration: `lead_event` trigger refusing UPDATE and DELETE per row, and a statement-level trigger refusing TRUNCATE (BR5.11; AC5.4.3, AC5.4.4). Tests: UPDATE, DELETE and TRUNCATE each refused with an error.
- [x] 2.2 Migration: replace the `follow_up` guard function so it refuses any change to `lead_id` on every row, and any change to `completed_at` on DONE and CANCELLED rows (BR5.12). Tests: a change to `lead_id` on a PLANNED row is refused; a change to `completed_at` on a DONE row is refused; a normal status change on a PLANNED row still works.
- [x] 2.3 `makemigrations --check` reports no change after the migrations (R5.5).

### Step 3: Time helpers (domain_shared)

- [x] 3.1 Week window helper in `domain_shared/time_core.py`: most recent Sunday 00:00 Dhaka up to the next Sunday 00:00 Dhaka, half-open, converted to UTC (BR5.4). Uses the U4 Dhaka-day helper.
- [x] 3.2 Unit tests with no database: Wednesday 16 December 2026 gives 13 to 20 December; Sunday 13 December 00:00 is inside; Sunday 20 December 00:00 is outside; a Saturday inside is counted (AC5.2.1 to AC5.2.4).

### Step 4: Business logic

- [x] 4.1 Team service: the salesperson list in id order with paging; per salesperson the Overdue count (PLANNED, owner, Dhaka date before today) and the weekly Done count (DONE, owner, `completed_at` in the window), computed on read in one aggregate query per page (BR5.2, BR5.3, BR5.5, BR5.6; AC5.1.1, AC5.1.2, AC5.1.4, AC5.2.2, AC5.2.3, AC5.2.5).
- [x] 4.2 History service: the lead's events in occurred-time then id order, paged 50; actor name and Dhaka label per entry; the facts per event type (BR5.8, BR5.9; AC5.3.1 to AC5.3.4, AC4.3.5).
- [x] 4.3 Unit tests with no database: the window and the grouping on plain values; the fact rendering per event type (AC5.3.2, AC5.3.3, AC5.3.4).
- [x] 4.4 Correction 3: a comment in `_lock_and_read` (followups services) states that `lead_id` is immutable on every row by BR5.12, so the unlocked read is safe (BR5.13).

### Step 5: API and endpoints

- [x] 5.1 Serializers for the team response and the history response (the shapes in `functional-spec.md` sections 3 and 4).
- [x] 5.2 `GET /api/team`: order 401, 403 (salesperson), then the `page` check (422 naming `page`), then the query (BR5.1, BR5.2; AC5.1.3, AC5.1.5).
- [x] 5.3 `GET /api/leads/<id>/history`: order 401, then 404 (another salesperson's lead, or a missing lead), then the `page` check (422), then the query (BR5.7; AC5.3.5).
- [x] 5.4 PUT, PATCH and DELETE on an entry return 405 (BR5.10; AC5.4.1, AC5.4.2).
- [x] 5.5 API tests, each endpoint once with good input and once with bad input, status and body checked: a salesperson gets 403 on the team; a manager gets 200 with counts; `page=0` and `page=abc` give 422 naming `page`; another salesperson's history gives 404; a missing lead gives 404; PUT, PATCH and DELETE give 405; a Done after the read is counted on the next read (R5.7); a Done completed on a Sunday 00:00 Dhaka is counted and one at the next Sunday 00:00 is not (AC5.2.2, AC5.2.3); a Done planned in the window but completed after it is not counted (AC5.2.5); the history order and the actor and Dhaka time on each entry (AC5.3.1, AC5.3.2, AC4.3.5).
- [x] 5.6 Database tests: UPDATE, DELETE and TRUNCATE on lead_event refused (AC5.4.3, AC5.4.4); `lead_id` change refused on a row (BR5.12); one history event per action (AC5.4.5).
- [x] 5.7 Export the schema to `docs/api/openapi.yaml` and validate the exported file with `--validate --fail-on-warn` (correction 6).

### Step 6: Frontend behaviour (screens)

- [x] 6.1 Team page `templates/team/`: one row per salesperson with the name, Overdue count and weekly Done count; the window dates shown in Dhaka time; plain text when the list is empty (AC5.1.1, AC5.1.2).
- [x] 6.2 History screen `templates/history/`: entries in order, each with the actor, the Dhaka time and the facts (AC5.3.1 to AC5.3.4, AC4.3.5).
- [x] 6.3 Screen tests (Vitest): the team page section headings; a salesperson has no team link; the history entry labels.
- [x] 6.4 Correction 4 (end-to-end isolation): the end-to-end tests create their own sample data with a run marker and never reset or truncate the development database; a second run passes on the same database.
- [x] 6.5 End-to-end tests in `e2e/`: a manager reads the team page and the counts; a salesperson reads their own lead's history by keyboard at 375 px; a salesperson gets 403 on the team page (AC5.1.3).

### Step 7: Environment and build configuration

- [x] 7.1 `Makefile`: `make test`, `make lint`, `make audit` keep passing; coverage floors stay API 80% and web 65%.
- [x] 7.2 `compose.yaml`: no change; the triggers are added by migrations.

### Step 8: Documentation, traceability and records

- [x] 8.1 Update `README.md` (team page, history, Dhaka times).
- [x] 8.2 Correction 5: `traceability.json` for this unit maps every AC5.x.y, AC4.3.5 and NFR sub-ID to a plain file path; `source-manifest.json` lists the application source paths written.
- [x] 8.3 Correction 7: refresh `aidlc-docs/audit.md` through the supported engine mechanism; record the result in CONTEXT.md.
- [x] 8.4 Correction 8: run the course compliance checks (no secret, no placeholder line in a business document, no AI co-author, no CI, no hosted deployment, coverage floors, lock files committed, tests in their own folders, `_bmad/` and `aidlc-docs/` kept) and record the results in `code-summary.md`.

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
