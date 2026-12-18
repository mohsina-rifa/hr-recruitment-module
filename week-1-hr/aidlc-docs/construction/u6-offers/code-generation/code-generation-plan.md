# Code Generation Plan — u6-offers

BMAD agent: Dev (James)

## Summary

- Builds:
  - offer letters made from the clause catalogue, with a salary the recruiter enters inside the job's range;
  - the snapshot-difference warning;
  - Draft → Sent → Accepted / Declined / Expired / Withdrawn, with expiry at 00:00 Dhaka (settled before each write);
  - the opening limit under the job lock, and one open offer per applicant;
  - the printable Bangla and English letter;
  - hiring, with the job closing when full;
  - automatic withdrawal on Rejected, Withdrawn and back to Interview;
  - the offers panel and the Offers page, and the seed offers.
- Touches:
  - the new `app/offers/` modules (models, migration `0001_initial`, rules, services, selectors, serializers, api, views, seed, tests);
  - new templates and scripts for the offers panel, the Offers page and the letter;
  - changes to `config/urls.py`, `core/errors.py` (`CHECK_FIELDS`), `applicants-panel.js`, `recruiter/applicants_table.html`, `recruiter/base.html`, `app.css` (print rules), the seed command, `openapi.yaml` and `README.md`.
- Tests: about 110 AC-named scenario tests (US6.1–US6.10, plus AC1.1.2, AC2.3.5, AC2.5.3 and AC4.6.6), about 20 unit tests, 4 concurrency tests, about 15 Vitest tests and 5 Playwright flows on desktop and phone.
- Adds: one endpoint the contract did not name, `GET /api/v1/offers?job=&status=`, for the Offers page (Q1 A; recorded in `functional-spec.md`). No new dependency, field or index beyond the design.

Sources:
- functional design: `functional-spec.md` (W1–W9 and the endpoints table), `rules.md` (BR1–BR9), `entities.md`;
- NFR design: all six files;
- infrastructure design: `infrastructure-specification.md`, `cicd-pipeline.md`;
- `contract-summary.md` (C5, C8 and C9), `stories.md` and SRS v1.1.

## Steps

The order follows the team's custom testing posture:
1. acceptance scenarios first, written so they fail;
2. the code, until they pass;
3. unit tests for the business rules;
4. the whole suite.

The U1 test runners are reused, so the unit-scoped commands in `unit-test-instructions.md` run before the first scenario.

### A. Ready to test

- [x] 1. **Shared test helpers.** `app/offers/tests/support.py` holds:
  - `create_api`, `patch_api`, `send_api`, `respond_api`, `withdraw_api` and list helpers;
  - `at_offer(job)`, which reaches Offer through a real Completed interview using the U5 helpers;
  - `job_with(openings, hired=0)`.
  `conftest.py` holds the recruiter and interviewer clients with CSRF enforced, and a clause catalogue fixture.
  Then confirm that `python -m pytest app/offers --no-cov` runs. — test support

### B. Acceptance scenarios first (written failing)

- [x] 2. `test_us6_1_create.py`: AC6.1.1–AC6.1.10. Also:
  - salary below and above the range (422 `salary`);
  - a 401 on every endpoint and a 404 for an unknown application;
  - `GET /clauses` is read-only (POST, PATCH and DELETE answer 405).
  — US6.1, BR1.1–BR1.5
- [x] 3. `test_us6_2_warning.py`: AC6.2.1–AC6.2.5, including the warning fields and the warning repeated on the offer read used by the send step. — US6.2, BR2.1
- [x] 4. `test_us6_3_send.py`: AC6.3.1–AC6.3.6. Also:
  - a missing `expires_on` at send (422);
  - a PATCH with another field (422 naming it);
  - a Friday expiry date is accepted (NFR3.2);
  - send without CSRF (403 `csrf_failed`).
  — US6.3, BR3.1, BR3.2
- [x] 5. `test_us6_4_response.py`: AC6.4.1–AC6.4.6. — US6.4, BR4.1, BR4.2
- [x] 6. `test_us6_5_expiry.py`: AC6.5.1–AC6.5.5 at 23:59:59 and 00:00:00 Dhaka. Also, after the 409 in AC6.5.2, the row reads `expired` from the table (a `transaction=True` test, NFR12.20). — US6.5, BR5.1, BR5.4
- [x] 7. `test_us6_6_openings.py`: AC6.6.1, AC6.6.2 and AC6.6.4–AC6.6.6 through the jobs API, plus AC2.3.5 and AC2.5.3 with real hires. — US6.6, BR3.3, BR5.2, BR5.3, BR7.2
- [x] 8. `test_us6_7_one_open.py`: AC6.7.1–AC6.7.4 and AC6.7.6 for both lists, including `page_size` 0 and 101. Also an expired Sent offer does not block a new offer (BR5.4). — US6.7, BR6.1, BR9.2
- [x] 9. `test_us6_8_letter.py`: AC6.8.1, AC6.8.4–AC6.8.8 on the server-rendered page, plus markup in a clause shown as text. — US6.8, BR9.3
- [x] 10. `test_us6_9_hire.py`: AC6.9.1–AC6.9.6, plus `test_ac4_6_6_offer_to_hired_with_an_accepted_offer_succeeds`. — US6.9, BR7.1, BR7.2
- [x] 11. `test_us6_10_withdraw.py`: AC6.10.1–AC6.10.8. AC6.10.6 is tested with a failing audit write inside the move. Also the direct-withdraw reason rules. — US6.10, BR8.1, BR8.2
- [x] 12. `test_us6_concurrency.py`:
  - AC6.6.3, two sends for the last opening;
  - AC6.6.7, a send against an openings decrease;
  - AC6.7.5, two creates at the same moment;
  - a job lock held for more than 5 s answers `try_again`.
  Plus a direct insert of a second open offer, mapped to 409 `open_offer_exists`. — NFR7.15–NFR7.18
- [x] 13. `e2e/tests/offers.spec.ts` (desktop and phone):
  - create, send, record Accepted and hire from the Applicants page;
  - the warning in words;
  - a rejection withdraws the offer;
  - the letter prints only the letter, with Bangla text (AC6.8.2, AC6.8.3);
  - the panel with the keyboard only, and its loading and error states (AC6.1.7, AC6.1.9, AC6.1.10).

### C. Implementation until the scenarios pass

- [x] 14. **Models:** `Clause`, `Offer` and `OfferClause` in `app/offers/models.py`, with the `offer_salary_not_negative` check and the `one_open_offer` partial unique constraint. Migration `0001_initial` depends on applications `0003` and the user model. `offer_salary_not_negative` is added to `core.errors.CHECK_FIELDS` as `salary`. — entities.md
- [x] 15. **Rules** in `app/offers/rules.py` (pure, no database): `offer_is_expired`, `clauses_for`, `snapshot_warnings`, `salary_in_range` and `reserves_opening`. — BR1.3, BR1.4, BR2.1, BR5.1, BR5.2
- [x] 16. **Selectors:** `ids_of`, `for_application`, `for_job`, `get_for_update`, and the real `reserved_count` (one query) and `has_accepted_offer`. — BR5.2, BR7.1, NFR9.8, NFR9.9
- [x] 17. **Service:** `OfferService` with `create`, `update_expiry`, `send`, `respond` and `withdraw`, plus `_settle` (its own `locked()` block, committed) and `_settle_in_place`. Lock order: job (`lock_job`), then application, then offer. Each method audits and logs ids only. Also the real `withdraw_open_offer`, which logs on commit. — BR1–BR8, NFR7.15, NFR12.18–NFR12.20, NFR6.13, NFR6.14
- [x] 18. **API and URLs:** `serializers.py`, `api.py` and `config/urls.py` for the ten endpoints of the functional-spec table. Writes use `RoleBeforeCsrf`; reads use `IsRecruiter`. — NFR1.13, NFR5.29, NFR5.30, NFR5.32, NFR8.8
- [x] 19. **Pages:**
  - `offers.views`: the Offers page at `/recruiter/offers?job=`, and the letter page at `/offers/{id}/letter`;
  - templates `recruiter/offers.html` and `offers/letter.html`;
  - an Offers link in `recruiter/base.html`;
  - `@media print` rules in `app.css`;
  - the Offers button in `recruiter/applicants_table.html`.
  — BR9.3, BR9.5, NFR11.10, NFR11.11, NFR4.6
- [x] 20. **Scripts:** `offers-panel.js` (the dialog opened from the Applicants page: create, expiry, send with the warning repeated, response and withdraw) and `offers-page.js` (filters and paging in the link). They reuse `dialogs.js` and `staff-list.js`, use `x-text` only, and show loading, empty and error states in words. — BR2.1, BR9.5
- [x] 21. **Seed:** `offers.seed.seed_offers(recruiter, now)` runs in the seed command after `seed_interviews`. It adds the clause catalogue (some clauses in Bangla) when it is empty. When no offer exists, it moves the seed applicant with a Completed interview to Offer through `PipelineService`, then creates and sends one offer. The seed message names the offer count. — BR9.4, AC1.1.2
- [x] 22. **OpenAPI:** regenerate `openapi.yaml`. — NFR10.6

### D. Unit tests for the business rules

- [x] 23. `app/offers/tests/unit/test_rules.py`, with no database:
  - `offer_is_expired` at the cutoff;
  - `clauses_for` for both types;
  - `snapshot_warnings` for salary, type and neither;
  - `salary_in_range` at both ends;
  - `reserves_opening` for each status, and Hired with Accepted counted once.
- [x] 24. `test_service.py`, `test_seed.py` and Vitest files:
  - `test_service.py`: the audit details per action; log lines with no names, salaries or reasons; a failing audit write rolls back; query counts; both constraint names in the migration.
  - `test_seed.py`: run twice, and the message.
  - Vitest `offers-panel.test.js` and `offers-page.test.js`, plus new cases in `applicants-panel.test.js`.
- [x] 25. **Stub tests:** remove the last stub check in `test_pipeline_service.py`, and add a test that both counts reflect real offers. — NFR12.22

### E. Whole suite and records

- [x] 26. List every earlier test changed in `code-summary.md`. Then `make lint`, `make audit` and `make test` all pass, with the floors API ≥ 80% and web ≥ 65%.
- [x] 26a. **Fresh Docker build and seed check:**
  - `docker compose build --no-cache app`, then `docker compose up -d --wait`;
  - inside the container, run the seed twice;
  - check that the second run adds nothing and that no existing rows are changed or deleted (counts of jobs, applications, interviews, offers and clauses compared before and after).
  The contract's u6 path list now names `/offers?job=&status=`, and `openapi.yaml` matches it.
- [x] 27. README: the Offers panel and page, the letter, the opening limit, expiry, hiring and automatic withdrawal.
- [x] 28. Write `code-summary.md`, `source-manifest.json` and `traceability.json`, covering every U6 AC and BR, and record AC1.1.2, AC2.3.5, AC2.5.3 and AC4.6.6 as closed here.

## Assumptions

- `GET /api/v1/offers?job=&status=` is added for the Offers page (Q1 A). The contract's u6 path list did not name it; the functional design records it.
- The salary is recruiter-entered inside the job's current range (Q5 A). This is recorded against AC6.1.1.
- The check constraint is named `offer_salary_not_negative` and mapped in `CHECK_FIELDS`, so a raw negative salary answers 422 `salary`.
- No index beyond the foreign keys and `one_open_offer`.

## Story-to-step traceability

| Story | Steps |
|---|---|
| US6.1 | 2, 13, 14–18, 20, 23 |
| US6.2 | 3, 13, 15, 20, 23 |
| US6.3 | 4, 17, 18 |
| US6.4 | 5, 17 |
| US6.5 | 6, 15, 17, 23 |
| US6.6 | 7, 12, 16, 17 |
| US6.7 | 8, 12, 14, 19, 20 |
| US6.8 | 9, 13, 19 |
| US6.9 | 10, 13, 16 |
| US6.10 | 11, 13, 17 |
| Carried | AC1.1.2 in 21; AC2.3.5 and AC2.5.3 in 7; AC4.6.6 in 10 |

## Testing Contract

```json
{
  "version": 1,
  "methodology": "custom",
  "source": "team",
  "ordering": "For each Unit, first write every acceptance criterion and edge case as a runnable scenario test named after it, then implement the code until those scenarios pass, then write the unit tests for the business rules, and run the whole suite before the Unit is done.",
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
      "text": "Tests are part of every Unit's deliverable, not an add-on.\n\n- **Methodology**: custom\n- **Methodology evidence**: the person chose Q3 C, which mixes cadences: acceptance-level scenarios are written before the code (acceptance-test-first), while unit tests are written after the code (test-after). Neither `atdd` nor `test-after` alone describes that, so the methodology is `custom`.\n- **Ordering**: For each Unit, first write every acceptance criterion and edge case as a runnable scenario test named after it, then implement the code until those scenarios pass, then write the unit tests for the business rules, and run the whole suite before the Unit is done.\n- Every acceptance criterion and every edge case has at least one test, and that test is named after it (for example `refuses an application at 00:00 Dhaka time on the day after the deadline date`).\n- Unit tests cover every business rule and run away from the database and the network.\n- API tests call every endpoint at least once with good input and once with bad input, and check both the status code and the response body.\n- UI tests run the main flows in a real browser, live in their own folder (for example `e2e/`), and their config starts the app they test.\n- Tests live in their own folders, with their config, fixtures and test data committed.\n- One command (`make test` from a root `Makefile`, or the stack's own command) runs every test and writes a coverage report for each part.\n- Coverage floors: API at least 80% line coverage, web at least 65% line coverage. These floors are never lowered to make a step pass.\n- The QA checkpoints written during User Stories become the regression suite. Every bug fixed gets a test that would have caught it.\n- The whole suite passes locally before every push.\n- Test tooling is chosen with the tech stack at the architecture stage."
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
    "methodology": "custom",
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
      "Custom ordering - For each Unit, first write every acceptance criterion and edge case as a runnable scenario test named after it, then implement the code until those scenarios pass, then write the unit tests for the business rules, and run the whole suite before the Unit is done.",
      "Implementation and tests - preserve that exact ordering; do not convert it to layer-local TDD.",
      "Environment/build configuration.",
      "Documentation and traceability."
    ]
  },
  "input_sha256": "sha256:df1749a2822c7aa7c886053dd3443e60cb7cb3ace25b853467201861a4808722",
  "contract_sha256": "sha256:be6ed545ad924091c3ed5de6eea43ec9b790e1c7c2c274636aecf6b1ae867396"
}
```
