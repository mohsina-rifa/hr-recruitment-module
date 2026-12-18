# Code Generation Plan — u5-interviews

BMAD agent: Dev (James)

## Summary

- Builds: clash-free interview scheduling, rescheduling and cancelling; interviewer completion; the real Interview → Offer gate and automatic cancellation when an applicant leaves Interview; the Interviews page, My interviews and the Schedule dialog; seed interviews.
- Touches: the new `app/interviews/` modules (models, migration `0001_initial`, rules, services, selectors, serializers, api, views, seed, tests); new templates and scripts for the interview pages; changes to `config/urls.py`, `accounts/views.py`, `applicants-panel.js`, `recruiter/base.html`, the seed command, `openapi.yaml` and `README.md`.
- Tests: about 90 AC-named scenario tests (US5.1–US5.6 plus AC4.3.6, AC4.4.2 and AC4.6.5), about 20 unit tests, 3 concurrency tests, about 12 Vitest tests and 5 Playwright flows on desktop and phone.
- Adds: 1 data-model element no requirement asks for, the `(status, starts_at)` index (accepted as a technical optimisation); see Assumptions

Sources:
- functional design: `functional-spec.md`, `rules.md`, `entities.md`;
- NFR design: `security-design.md`, `performance-design.md`, `scalability-design.md`, `reliability-design.md`, `observability-design.md`, `logical-components.md`;
- infrastructure design: `infrastructure-specification.md`, `cicd-pipeline.md`;
- `contract-summary.md` (C1, C7 and C9), `stories.md` and SRS v1.1.

## Steps

The order follows the team's custom testing posture:
1. acceptance scenarios first, written so they fail;
2. the code, until they pass;
3. unit tests for the business rules;
4. the whole suite.

The U1 test runners are reused, so the unit-scoped commands in `unit-test-instructions.md` run before the first scenario.

### A. Ready to test

- [x] 1. **Shared test helpers** in `app/interviews/tests/support.py`:
  - a recruiter client and an interviewer client, with CSRF enforced;
  - a second interviewer;
  - an application at Interview, made through U4's helper;
  - `schedule_api`, `reschedule_api`, `cancel_api` and `complete_api` helpers;
  - a `dhaka(y, m, d, h, mi)` helper returning an aware datetime.

  Then confirm that `python -m pytest app/interviews --no-cov` runs. — test support

### B. Acceptance scenarios first (written failing)

- [x] 2. `test_us5_1_schedule.py`: AC5.1.1–AC5.1.7. It covers 201 with the UTC times; the wrong step (409); `ends_at` (422); `interviewer` (422); interviewer 403; paging; and `page_size` 101 (422). It adds an anonymous 401 on every endpoint, a 404 for an unknown application, a naive datetime (422), and `page_size` 0 (422). It also covers `GET /users?role=interviewer`: id and name only, a missing or unknown `role` (422), and an interviewer (403). — US5.1, BR1.1–BR1.4, BR1.6
- [x] 3. `test_us5_2_clashes.py`: AC5.2.1–AC5.2.6. It covers back-to-back allowed; an interviewer clash (409 `interviewer_clash`); an applicant clash across jobs with a different interviewer and a different letter case (409 `applicant_clash`); a cancelled slot rebooked; and the two-thread race with exactly one success. — US5.2, BR2.1–BR2.4
- [x] 4. `test_us5_3_weekend.py`: AC5.3.1–AC5.3.7, each checking the named field. — US5.3, BR1.5
- [x] 5. `test_us5_4_reschedule_cancel.py`: AC5.4.1–AC5.4.10, plus:
  - an empty PATCH (422);
  - a PATCH of only the interviewer, checked against the stored times;
  - a cancel without a CSRF token (403 `csrf_failed`);
  - DELETE answering 405, and deleting the application refused by PROTECT;
  - a failed reschedule writing no audit entry;
  - the Interviews page: rendered rows, filters in the link, the order Scheduled soonest first, a bad `status` filter (422), and the empty state (AC5.4.11).

  — US5.4, BR3.1–BR3.5, BR6.1
- [x] 6. `test_us5_5_my_interviews.py`: AC5.5.1–AC5.5.7, AC5.5.9–AC5.5.11 and the note rules. It covers own interviews only, shown in Dhaka time; another interviewer's interview (404); completing at 10:59 (409) and at 11:00 (200); a note of 1,001 characters (422); an empty or spaces-only note (422); completing a cancelled interview (409); a pipeline move by an interviewer (403); the empty state; paging; and `page_size` 101 (422). It adds a recruiter calling `/my/interviews` (403), the order on the page, and the order 401, 403, `csrf_failed` on complete. — US5.5, BR4.1–BR4.4, BR6.2
- [x] 7. `test_us5_6_pipeline.py`: AC5.6.1–AC5.6.6 through U4's move API, plus the carried tests:
  - `test_ac4_3_6_moving_back_to_screening_cancels_the_scheduled_interview_and_audits_it`;
  - `test_ac4_4_2_rejecting_from_offer_remembers_offer`, which reaches Offer through a real Completed interview;
  - `test_ac4_6_5_interview_to_offer_without_a_completed_interview_answers_409_explaining_why`.

  — US5.6, BR5.1–BR5.3
- [x] 8. `test_us5_concurrency.py`:
  - a move and a reschedule on the same application at the same moment both finish, with no deadlock;
  - the application row lock held from a second connection for over 5 s gives a reschedule 409 `try_again`, with nothing changed.

  — NFR7.13, NFR7.14
- [x] 9. `e2e/tests/interviews.spec.ts` (desktop and phone):
  - a recruiter schedules from the Applicants page;
  - a clash keeps the dialog open with the message;
  - the recruiter reschedules and cancels with a reason on the Interviews page;
  - an interviewer completes a past interview with a note on My interviews;
  - My interviews is readable at 360 px and works with the keyboard only (AC5.5.8);
  - loading and error states (AC5.4.12, AC5.4.13, AC5.5.12), using a route stub for the 500.

  — US5.1, US5.4, US5.5

### C. Implementation until the scenarios pass

- [x] 10. **Model:** add `Interview` to `app/interviews/models.py`. It has these fields:
  - `application` and `interviewer` as PROTECT foreign keys (no `created_by`: the SRS does not ask for it on Interview, and the `interview.scheduled` audit entry already records who booked it);
  - `applicant_key`, `starts_at`, `ends_at`;
  - `status` (scheduled, completed or cancelled);
  - `note`, `cancel_reason`, `completed_at`, `cancelled_at` and `created_at`.

  `Meta.constraints` hold the `ends_after_starts` check and the `no_interviewer_clash` and `no_applicant_clash` exclusion constraints. They use a `TsTzRange` Func with `RangeBoundary()` and `RangeOperators`, conditioned on Scheduled or Completed. Add an index on `(status, starts_at)`. Write migration `0001_initial`, depending on `("core", "0001_btree_gist")`, `("applications", "0003_pipeline_event_append_only_trigger")` and the user model. — entities.md, NFR9.6, NFR9.7, NFR12.16
- [x] 11. **Rules** in `app/interviews/rules.py`:
  - `weekend_field(start, end)`, built on `core.time.touches_weekend`;
  - `clean_text` (NFC and trim);
  - the list-order expressions.

  — BR1.5, BR6.1, BR6.2, NFR3.1
- [x] 12. **Selectors** in `app/interviews/selectors.py`:
  - `recruiter_list(filters)` and `mine(interviewer)`, both using `select_related` and the four-key order;
  - `interviewers()`;
  - the real `has_completed_interview` (any Completed interview).

  — BR5.1, BR6.1, BR6.2, NFR9.6
- [x] 13. **Service:** `InterviewService` in `app/interviews/services.py`.
  - `schedule`, `reschedule`, `cancel` and `complete`: field checks first; then, inside `locked()`, the application row lock (through `applications.selectors.get_for_update`), then `select_for_update` on the interview; then the status and step checks; then the write and `audit.record`. `complete` locks only the interview.
  - The real `cancel_scheduled(application_id, actor, now)`: it locks the Scheduled interviews, cancels each one and audits it with `by_pipeline`.
  - Each method writes one `interview.<action>` log line, holding ids and the result only.

  — BR1.2–BR5.2, NFR7.13, NFR7.14, NFR12.14, NFR12.15, NFR6.11, NFR6.12
- [x] 14. **API:** `app/interviews/serializers.py` and `api.py`, plus `config/urls.py`.
  - The recruiter list and schedule view, the reschedule (PATCH) view and the cancel view use the `RoleBeforeCsrf` mixin.
  - The interviewer list view uses `IsRecruiter`.
  - The my-list and my-detail views use `IsInterviewer`.
  - `MyInterviewCompleteView` has `csrf_after_role = True` and `[IsInterviewer, CsrfChecked]`.
  - Lists use `paginate_or_first`. A 401, 403 or `csrf_failed` is logged by the view.

  — BR1.1, BR1.6, BR4.1, NFR1.11, NFR1.12, NFR5.24–NFR5.27, NFR8.7
- [x] 15. **Pages:**
  - `interviews.views.recruiter_interviews_page`, at `/recruiter/interviews`, with `templates/recruiter/interviews.html`.
  - `interviews.views.my_interviews_page`, which replaces `accounts.views.my_interviews_page`. Its route moves in `config/urls.py`, and `templates/interviewer/my_interviews.html` becomes the real list. It shows a heading and a sign-out link and extends the root `base.html`.
  - An Interviews link in `recruiter/base.html`.
  - No `safe` filter anywhere.

  — W6, BR6.3, BR6.4, NFR5.28, NFR11.8, NFR11.9
- [x] 16. **Scripts:**
  - `app/static/js/interviews-panel.js`: filters and paging in the link, loading, empty and error states, and the Reschedule and Cancel dialogs.
  - `app/static/js/my-interviews.js`: the list and the Complete dialog.
  - `applicants-panel.js` gains the Schedule dialog for rows at Interview, with the interviewer list fetched on open and the `+06:00` offset built from the date and time inputs.
  - All three use `x-text` only, with focus handling and Escape as in U4.

  — BR6.3, BR6.4
- [x] 17. **Seed:** `seed_interviews(recruiter, now)` in `app/interviews/seed.py`. It is imported inside the seed command's `handle()` and called in the same atomic block after `seed_pipeline`. It adds nothing when an interview exists. Otherwise it books one Scheduled and one Completed interview on Sunday to Thursday dates for the seed applicant at Interview, using the seeded interviewers. The "Seed done" message gains the interview count. — NFR12.17
- [x] 18. **OpenAPI:** regenerate `openapi.yaml` with the seven endpoints. — NFR10.5

### D. Unit tests for the business rules

- [x] 19. `app/interviews/tests/unit/test_rules.py`, with no database:
  - `weekend_field` for every AC5.3 case and the Thursday 23:00 to Friday 00:00 edge;
  - `clean_text` with Bangla text and the 500, 501, 1,000 and 1,001 character limits.
- [x] 20. `app/interviews/tests/test_service.py`:
  - each audit entry's action and details (ids and times only; reschedule `before` and `after`);
  - log lines carrying no names, emails, notes or reasons;
  - `cancel_scheduled` returning its count and leaving Completed interviews alone;
  - a failing `record` inside a move rolling the move back;
  - query counts for the lists (1 and 20 rows) and for a schedule;
  - both constraint names present in the migration;
  - markup in a note and a reason escaped on the pages.
- [x] 21. `app/interviews/tests/test_seed.py`: the first run adds the interviews through the service; a second run changes nothing. Extend the existing seed command test for the new message.
- [x] 22. `web/tests/interviews-panel.test.js`, `web/tests/my-interviews.test.js`, and new cases in `web/tests/applicants-panel.test.js`:
  - the filter link;
  - loading, empty and error states;
  - the 201, 409, 422 and 500 handling;
  - the Dhaka offset building;
  - the required note.

### E. Whole suite and records

- [x] 23. Update the earlier tests that relied on the U4 stubs, if any (for example a U4 test expecting Interview → Offer to answer 409 with a Completed interview present), and list each in `code-summary.md`. Then `make lint`, `make audit` and `make test` all pass, with the floors API ≥ 80% and web ≥ 65%.
- [x] 24. README: the Interviews page, My interviews, the clash and weekend rules, and Interview → Offer now enabled.
- [x] 25. Write `code-summary.md`, `source-manifest.json` and `traceability.json`, covering every U5 AC and BR, and record AC4.3.6, AC4.4.2 and AC4.6.5 as closed here.

## Assumptions

- Added during the build to keep duplication at 0 clones (no new behaviour; see code-summary.md): the shared scripts `dialogs.js`, `interview-slot.js` and `staff-list.js`, the partials `interviews/slot_fields.html`, `interviews/table.html`, `partials/pager.html`, `partials/list_status.html` and `partials/staff_table.html`, and U4's Applicants table moved into `recruiter/applicants_table.html`.
- `Interview.created_by` is dropped at plan approval: the SRS asks for it on Offer only, so who booked an interview is read from the existing audit entry.
- Step 10 adds the index on `(status, starts_at)`. It backs the ordered lists of performance-design NFR9.6. No requirement names it.

## Story-to-step traceability

| Story | Steps |
|---|---|
| US5.1 | 2, 9, 10, 13, 14, 16 |
| US5.2 | 3, 8, 10, 13 |
| US5.3 | 4, 11, 19 |
| US5.4 | 5, 9, 13, 14, 15, 16, 22 |
| US5.5 | 6, 9, 12, 13, 14, 15, 16, 22 |
| US5.6 | 7, 12, 13, 20 |
| Carried | AC4.3.6, AC4.4.2 and AC4.6.5 in 7 |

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
