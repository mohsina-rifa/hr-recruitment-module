# Code Generation Plan — u4-pipeline-screen

BMAD agent: Dev (James)

## Summary

- **Builds:**
  - the applicant pipeline: `allowed_moves`, `PipelineService.move` with the job → application locks, the version check and `try_again`;
  - the append-only `PipelineEvent` history;
  - the recruiter applicants, detail, move, history and CV-download API;
  - the recruiter applicants page with its Move dialog and history panel;
  - the real `hired_count`;
  - temporary interview and offer checks until U5 and U6;
  - the seed moves.
- **Touches:**
  - new modules in `app/applications/`: models (`PipelineEvent`), migration `0002`, rules, services, selectors, serializers, api, views, seed, tests;
  - new area `app/interviews/` (`apps.py`, `selectors.py`, `services.py`);
  - new `app/offers/services.py`;
  - new `app/templates/recruiter/applicants.html` and `app/static/js/applicants-panel.js`;
  - new `web/tests/applicants-panel.test.js` and `e2e/tests/pipeline.spec.ts`;
  - changes to `config/settings.py` (`INSTALLED_APPS`), `config/urls.py`, `core/pagination.py` (`paginate_or_first`), `core/tests/test_import_cycles.py` (`AREAS`), `recruiter/base.html` (navigation), the seed entry point, `openapi.yaml` and `README.md`.
- **Tests:**
  - about 75 AC-named scenario tests for US4.1–US4.9, plus AC2.4.5, AC3.2.2 and AC3.2.3;
  - about 20 unit tests;
  - 2 concurrency tests;
  - about 10 Vitest tests;
  - 5 Playwright flows, on desktop and phone.

Sources:
- functional design: `functional-spec.md`, `rules.md`, `entities.md`, `frontend-components.md`;
- NFR design: `security-design.md`, `performance-design.md`, `scalability-design.md`, `reliability-design.md`, `observability-design.md`, `logical-components.md`;
- infrastructure design: `infrastructure-specification.md`, `cicd-pipeline.md`;
- `contract-summary.md` C1 and C6–C9; `stories.md` v0.5; SRS v1.1.

## Steps

The order follows the team's custom testing posture:
1. acceptance scenarios first, which fail;
2. the code, until they pass;
3. unit tests for the business rules;
4. the whole suite.

The U1 test runners are reused, so the unit-scoped commands in `unit-test-instructions.md` run before the first scenario.

### A. Ready to test

- [ ] 1. **Interviews area:** create `app/interviews/` (`__init__.py`, `apps.py`, `selectors.py`, `services.py`), add it to `INSTALLED_APPS`, and add `interviews` to `AREAS` in `core/tests/test_import_cycles.py`. Create `app/offers/services.py`. Add the four temporary functions with the C7 and C8 signatures, each with a comment naming U5 or U6:
  - `interviews.selectors.has_completed_interview(application_id) -> False`;
  - `interviews.services.cancel_scheduled(application_id, actor, now) -> 0`;
  - `offers.selectors.has_accepted_offer(application_id) -> False`;
  - `offers.services.withdraw_open_offer(application_id, actor, now) -> False`.

  Then confirm that `python -m pytest app/applications --no-cov` still passes. — BR5.1
- [ ] 2. **Shared test helpers** in `app/applications/tests/support.py`:
  - make an application at a given step directly;
  - a signed-in recruiter client and a signed-in interviewer client, both with CSRF enforced;
  - a `move_api(client, id, to_step, reason, version)` helper.

  — test support

### B. Acceptance scenarios first (written failing)

- [ ] 3. `test_us4_1_list.py`: AC4.1.1–AC4.1.9 on `GET /api/v1/applications`:
  - rows with name, job, step, applied date, version and `allowed_moves`;
  - the seven counts adding up to the total, following the job filter only;
  - the job and step filters;
  - newest and oldest sort, with the id as tiebreaker;
  - Screening offers only its moves, and Hired and Withdrawn offer none;
  - an empty result;
  - `page_size` 101 → 422;
  - the next page keeps the filters;
  - a page past the end → page 1;
  - a non-numeric `job` → 422.

  Also the page `/recruiter/applicants`: rendered rows, filters in the link, the empty state, working with JavaScript off. — US4.1
- [ ] 4. `test_us4_2_forward.py`: AC4.2.1–AC4.2.6, plus `test_ac2_4_5_moves_on_a_job_closed_at_its_deadline_are_allowed_as_before`. — US4.2, US2.4
- [ ] 5. `test_us4_3_back.py`: AC4.3.1–AC4.3.5. — US4.3
- [ ] 6. `test_us4_4_reject.py`: AC4.4.1 and AC4.4.3–AC4.4.7, plus `test_ac3_2_2_a_rejected_applicant_applying_to_the_same_open_job_again_answers_409`, which rejects through the move API and then applies through U3's API. — US4.4, US3.2
- [ ] 7. `test_us4_5_withdraw.py`: AC4.5.1–AC4.5.5, plus `test_ac3_2_3_a_withdrawn_applicant_applying_to_the_same_open_job_again_answers_409`. — US4.5, US3.2
- [ ] 8. `test_us4_6_refused.py`:
  - AC4.6.1–AC4.6.3: the 409 body, the unknown step, and nothing changed;
  - in U4, Interview → Offer and Offer → Hired answer 409 with the explaining message (temporary gates);
  - a move without a CSRF token → 403 `csrf_failed`;
  - an interviewer → 403, and an anonymous visitor → 401.

  — US4.6
- [ ] 9. `test_us4_7_history.py`:
  - AC4.7.1–AC4.7.7: order, UTC with Dhaka shown on the page, 405 for PUT, PATCH and DELETE, the model and queryset refusing changes, interviewer 403, paging at most 100, and the no-moves message;
  - history `page_size` 101 → 422.

  — US4.7
- [ ] 10. `test_us4_8_concurrency.py`:
  - AC4.8.1–AC4.8.3: two threads with a barrier, one 200 and one 409 with the body, and one history entry;
  - AC4.8.4: a stale version;
  - AC4.8.5: a real lock held over 5 s → 409 `try_again`, with nothing changed.

  — US4.8
- [ ] 11. `test_us4_9_cv.py`:
  - AC4.9.1–AC4.9.5: an attachment with the original name (including a Bangla name through `filename*`), the content type, `nosniff`, `no-store`, 401, 403, 404, and the stored name being the generated one;
  - a missing file → 404.

  — US4.9
- [ ] 12. `e2e/tests/pipeline.spec.ts`, signed in as the recruiter, on desktop and phone:
  - move forward;
  - move back with a reason;
  - reject and undo;
  - withdraw;
  - a refused move (back without a reason) keeps the dialog open with the message beside it (AC4.6.4);
  - the sending state (AC4.1.10);
  - the history panel;
  - the CV link downloads;
  - the dialog works with the keyboard only;
  - readable at 360 px.

  — US4.1, US4.6, US4.7, US4.9

### C. Implementation until the scenarios pass

- [ ] 13. **Model:** add `PipelineEvent` to `app/applications/models.py` with:
  - `application` and `actor` foreign keys using `on_delete=PROTECT`;
  - `from_step`, `to_step`, `reason` and `created_at`;
  - a check that `from_step <> to_step`;
  - an index on `(application, created_at, id)`;
  - `save()` and `delete()` raising `AppendOnlyError`, with an append-only queryset whose `update()` and `delete()` also raise.

  Add an Application index on `(step, created_at)`. Write migration `0002`. — entities.md, NFR12.12, NFR9.5
- [ ] 14. **Rules** in `app/applications/rules.py`:
  - a `Move` value (kind, `reason_required`);
  - `allowed_moves(step, rejected_from) -> dict[str, Move]`, the pure BR1.1 table;
  - `clean_reason` (NFC, trim).

  — BR1.1, BR1.2, BR1.3
- [ ] 15. **Selectors** in `app/applications/selectors.py`:
  - `get_for_update(application_id)`, with no `select_related`;
  - `applicant_rows(filters)` with `select_related("job")`;
  - `step_counts(job_id)` as one grouped query, zero-filled;
  - `history_for(application_id)`;
  - the real `hired_count` (step = hired), and `hired_count_subquery` wrapped in `Coalesce(..., 0)`.

  Add `paginate_or_first` to `core/pagination.py`. It falls back to page 1 only for a page past the end and never swallows `Invalid`. — BR4.3, BR4.4, BR5.3, NFR8.5, NFR9.5
- [ ] 16. **Service:** `PipelineService.move(application_id, actor, now, to_step, reason, version)` in `app/applications/services.py`. Before any lock it checks the fields and cleans the reason. Then `with locked():` it does, in order:
  1. `lock_job`, then `get_for_update`;
  2. the version check, raising `MoveRefused(reason="stale")`;
  3. the allowed-move check, raising `MoveRefused("conflict")`;
  4. the required reason, raising `Invalid(reason)`;
  5. the gates, through imports inside the function body, raising `MoveRefused("gate")`;
  6. the update of step, `rejected_from` and `version + 1`;
  7. one `PipelineEvent`;
  8. `audit.record("application.moved", {step: {from, to}})`;
  9. the side effects.

  `MoveRefused(Conflict)` carries `current_step` and `allowed_moves` through `extra`. — BR1.4–BR2.4, BR5.2, NFR7.10–NFR7.12, NFR12.11
- [ ] 17. **API:** `app/applications/serializers.py` and `api.py`, plus `config/urls.py`:
  - `ApplicationListView`, `ApplicationDetailView` and `ApplicationHistoryView` (GET only), each with `IsRecruiter`;
  - `ApplicationMoveView`, with `RoleBeforeCsrf` and a `check_permissions` override that logs `csrf_failed`;
  - `ApplicationCvView`, returning a `FileResponse` attachment with `nosniff` and `no-store`;
  - the `application.move` and `application.cv_download` log events, carrying ids and steps only.

  — BR3.1, BR4.1, BR4.2, NFR5.20–NFR5.22, NFR6.7–NFR6.10
- [ ] 18. **Page:** `recruiter_applicants_page` in `views.py` with `staff_page_required("recruiter")`, rendering `recruiter/applicants.html` from the same selectors: counts, the filter GET form, the table, the pager, and the dialogs' markup. Add the Jobs | Applicants navigation to `recruiter/base.html`. Use no `safe` filter. — W5, NFR5.23, NFR11.6, NFR11.7
- [ ] 19. **Script:** `app/static/js/applicants-panel.js` (Alpine CSP, through `api.js`). It handles:
  - filters and paging kept in the link;
  - loading, empty and error states;
  - the Move dialog: allowed moves, the required-reason marker, the sending state, 409 and 422 messages beside the control with the row refreshed from the 409 body, and a plain error on 500;
  - the history panel with paging;
  - `x-text` only;
  - focus handling and Escape.

  — BR4.6, frontend-components.md
- [ ] 20. **Seed:** `seed_pipeline(recruiter, now)` in `app/applications/seed.py`, called from the seed entry point after `seed_applications`. It does nothing when a `PipelineEvent` exists. Otherwise it moves seeded applicants to Screening, Interview, Rejected (with a reason) and Withdrawn (with a reason). — BR6.1, NFR12.13
- [ ] 21. **OpenAPI:** regenerate `openapi.yaml` with the five endpoints. — NFR10.4

### D. Unit tests for the business rules

- [ ] 22. `app/applications/tests/unit/test_moves.py`, with no database:
  - `allowed_moves` for every step, including every `rejected_from`;
  - `reason_required` per kind;
  - `clean_reason` with Bangla text and 500 and 501 characters;
  - `paginate_or_first` with a fake paginator.
- [ ] 23. `app/applications/tests/test_pipeline_service.py`:
  - `version` goes up by 1;
  - `rejected_from` is set and cleared;
  - the audit entry details hold the steps only;
  - the side effects are called for the right moves (patched);
  - a raising side effect rolls everything back;
  - log lines carry no name, email, reason or file name;
  - the query count is the same for 1 and 20 rows;
  - the `hired_count` integration test (applications set to Hired directly), with `hired_count_subquery` agreeing and the is-open rule turning false when full;
  - the escaping of markup in a name and a reason on the page.
- [ ] 24. `app/applications/tests/test_seed.py` (extend): the first run adds the moves through the service; a second run changes nothing.
- [ ] 25. `web/tests/applicants-panel.test.js`:
  - the filter link;
  - loading, empty and error states;
  - the sending state;
  - handling 200, 409, 422 and 500;
  - required-reason marking;
  - the history panel.

### E. Whole suite and records

- [ ] 26. `make lint`, `make audit` and `make test` all pass, with the floors API ≥ 80% and web ≥ 65%. U2's jobs-panel paging tests stay green.
- [ ] 27. README: the Applicants page, moves and history, CV download for recruiters, and the temporary refusal of Offer and Hired until U5 and U6.
- [ ] 28. Write `code-summary.md`, `source-manifest.json` and `traceability.json` covering every U4 AC and BR. Mark AC4.3.6, AC4.4.2 and AC4.6.5 as completed in U5, and AC4.6.6 in U6. Record AC2.4.5, AC3.2.2 and AC3.2.3 as closed here.

### F. Changes requested at the first U4 approval request

The person asked for: "Verify pipeline history immutability against the approved SRS and enforce database-level protection if required. Replace the cross-module private helper import with an appropriate shared public helper. Preserve existing acceptance criteria and scope."

- [ ] 29. Test first, in `test_us4_7_history.py`. `test_ac4_7_4_the_database_refuses_raw_sql_that_edits_or_deletes_a_history_entry` covers both raw SQL UPDATE and raw SQL DELETE. `test_ac4_7_4_the_database_still_accepts_new_history_entries_in_bulk` checks that new entries can still be added. Both raw SQL tests failed before step 30.
- [ ] 30. Migration `0003_pipeline_event_append_only_trigger`: a PostgreSQL `BEFORE UPDATE OR DELETE` row trigger on `applications_pipelineevent` raises "Pipeline history is append-only". Its reverse drops the trigger and the function. This applies the SRS rules that PipelineEvent is "never edited or deleted" (FR4.7) and that constraints live "in the database, not only in code".
- [ ] 31. Test first, in `core/tests/unit/test_pagination.py`, with two `page_links` unit tests. Then move `jobs.views._page_links`, unchanged, to the public `core.pagination.page_links`. `jobs/views.py` and `applications/views.py` both import it from there.
- [ ] 32. Rerun `make test`, `make lint` and `make audit`. Update `code-summary.md` and `source-manifest.json`. No acceptance criterion and no scope change.

## Assumptions

- U4 adds the Application index on `(step, created_at)` for the step filter without a job. No requirement names it.
- The applicants page lives at `/recruiter/applicants`, next to U2's `/recruiter/` jobs page.

## Story-to-step traceability

| Story | Steps |
|---|---|
| US4.1 | 3, 12, 15, 17, 18, 19, 25 |
| US4.2 | 4, 14, 16, 22, 23 |
| US4.3 | 5, 14, 16, 22 |
| US4.4 | 6, 14, 16, 22 |
| US4.5 | 7, 16 |
| US4.6 | 8, 12, 16, 19 |
| US4.7 | 9, 12, 13, 17 |
| US4.8 | 10, 16 |
| US4.9 | 11, 12, 17 |
| Carried | AC2.4.5 in 4; AC3.2.2 in 6; AC3.2.3 in 7 |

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
