# CRM Project 2, Sales Follow-ups: QA Checkpoints

BMAD agent: Test Architect and Quality Advisor (Quinn)
Status: version 1.5 (AC1.5.5 restored and its search implemented, message efd9ca7a), approved by the user on 2026-12-19 at version 1.1 (QA checkpoints gate); the unit column is finalised at Units Generation. All 142 named tests and the P1, P2 and P3 risk priorities are retained. The unit mapping is final from Units Generation: five units, U1 to U5, one per approved epic (units/unit-of-work.md). Built from the approved SRS (version 1.1, section 7 verification table), the approved epics (version 1.1), and the approved user stories (version 1.1, 27 stories and 135 acceptance criteria). Version 1.1 keeps the v1.0 checkpoints, adds risk-based priority, maps all 135 criteria to named tests and units (section 6), and covers the six product-lead findings R-01 to R-06 (section 7). No story, criterion or requirement ID is changed or added. Test-after method and coverage thresholds are preserved. No test has been executed.

## Change Log

| Date | Version | Description | Author |
|---|---|---|---|
| 2026-12-21 | 1.5 | Restored AC1.5.5 (message efd9ca7a) with its search implemented in the lead list API and page (names and follow-up notes, role-scoped, paged). Count 135 criteria and rows. | AI-DLC scope correction |
| 2026-12-21 | 1.4 | Scope correction, not a requirement removal: AC1.5.5 (search) removed from the QA map; 134 criteria and 134 rows. Bangla and English names row keeps AC1.5.4 (NFR8). NFR8's search clause has no criterion after this correction and is not built; raised for approval. Approved by the user (message 398a5af4). | AI-DLC scope correction |
| 2026-12-19 | 1.3 | Unit column finalised at Units Generation: U1 to U5 mapped to the five approved epics, as in units/unit-of-work.md. No test, story or priority changed. | Test Architect (Quinn) |
| 2026-12-19 | 1.2 | Approved at the QA checkpoints gate by the user. 142 named tests and risk priorities retained. Unit mapping to be finalised at Units Generation. | Test Architect (Quinn) |
| 2026-12-19 | 1.1 | Validated and refined (no regeneration). Added risk-based priority (section 5), the 135-criterion test map with named tests and units (section 6), and the R-01 to R-06 coverage (section 7). Added the provisional unit per epic. Checkpoint checks extended for R-01 to R-06. | Test Architect (Quinn) |
| 2026-12-19 | 1.0 | First draft: one checkpoint per epic and a release checkpoint. Entry and exit criteria, test layers, stories covered and evidence for each. | Test Architect (Quinn) |

## 1. Rules That Apply at Every Checkpoint

- Test-after method, per the team practice: each layer (database, API, screen) is built, then its tests are written and run, before the next layer counts as done.
- Unit tests stay away from the database and the network. Concurrency, constraint, trigger and transaction tests run against the real PostgreSQL 17 database in the API tests.
- API tests call each endpoint once with good input and once with bad input, and check the status code and the body.
- Browser tests (Playwright) live in their own folder and start the app they test. They cover the main flows: plan a follow-up, mark Done, view Today, and reassign a lead.
- Coverage is reported per part. API at least 80% line coverage; web at least 65% line coverage (NFR6). Thresholds are not lowered to pass a step.
- A bug that is fixed gets a test that would have caught it.
- No test may always pass (for example `assert True`).
- The linter reports no errors; no lint rule is switched off to hide a warning.
- A checkpoint passes only when every test in its scope passes and its exit criteria are met.

## 2. Checkpoints

### QA-0: Set-up gate (Epic 1, Foundation)

- **Stories:** US1.1, US1.6
- **Requirements:** NFR5, NFR6, NFR11, C2
- **Entry:** Epic 1 code is built; the Compose file, Dockerfiles and Makefile exist.
- **Test layers:** Fresh-clone run in a clean environment; API tests for the health endpoint; coverage reports; lint; audit.
- **Checks:**
  - `docker compose up` builds and starts every service from a fresh clone (AC1.1.1).
  - `make install` and `make test` finish with no manual database or environment step (AC1.1.2).
  - Seed data is present on first start (AC1.1.3).
  - Schema changes apply through migrations only (AC1.1.4).
  - Coverage report is written for API and web; API at least 80%, web at least 65% (AC1.6.1 to AC1.6.3).
  - No secret is committed; `.env.example` lists every setting with fake values (AC1.6.4).
  - Logs hold no password, token or personal data (AC1.6.5).
  - R-06: the API test checks that every service named in the SRS (application, database, web) starts healthy from a fresh clone (AC1.1.1).
- **Exit criteria:** every check above passes; `make lint` and `make audit` report no errors and no high or critical package issue.
- **Evidence:** the test command output, the coverage report paths, and the audit output, recorded in the implementation notes.

### QA-1: Access and leads gate (Epic 1 remainder and Epic 2)

- **Stories:** US1.2, US1.3, US1.4, US1.5, US2.1, US2.2, US2.3, US2.4
- **Requirements:** A1, A2, FR1.1, FR1.2, FR5.1, FR5.2, FR5.3, NFR2, NFR3, NFR8, NFR9, NFR10
- **Entry:** QA-0 passed.
- **Test layers:** API tests for login, lead create, lead list and reassignment (good and bad input each); unit tests for role and owner rules; a concurrency test for two simultaneous lead owner changes; browser test for keyboard-only login and the 375 px layout.
- **Checks:**
  - Login returns 401 for bad or missing credentials; passwords are stored hashed (AC1.2.2 to AC1.2.4).
  - Another salesperson's record returns 404; a manager's salesperson-only action returns 403 (AC1.3.1, AC1.3.4).
  - Bad input returns 422 naming the field; a conflict returns 409; no stack trace reaches the user (AC1.4.1, AC1.4.2, AC1.4.4).
  - Bangla and English names are stored and listed unchanged (AC1.5.4, AC1.5.5).
  - A salesperson's create returns 403 and creates no lead (AC2.2.1, AC2.2.2).
  - Reassigning to the current owner returns 422 naming `assignee`; a reassignment with no follow-ups succeeds and writes history (AC2.3.2, AC2.3.3).
  - R-01: a manager target is refused with 422 naming `assignee` (AC2.3.4), and the second of two simultaneous owner changes returns 409 and shows the new owner (AC2.3.5).
  - Two simultaneous owner changes produce one applied change and one consistent result (AC2.3.5).
  - Lead list is scoped by role (AC2.4.1 to AC2.4.5).
- **Exit criteria:** every test named after these criteria passes; the 404 and 403 paths are checked in the body as well as the status.
- **Evidence:** API test report and browser test report for the login and layout flows.

### QA-2: Follow-up planning and lifecycle gate (Epic 3)

- **Stories:** US3.1 to US3.9
- **Requirements:** FR2.1, FR2.2, FR2.3, FR3.1, FR3.2, FR3.3, FR3.4, FR5.4, FR5.5, FR8.1, NFR1, A3, A4, A5, R-09, R-10
- **Entry:** QA-1 passed.
- **Test layers:** Unit tests for the clash, past-time and Overdue rules (no database); API tests for plan, Done, cancel and reschedule (good and bad input each); database tests for the partial unique index, the locked-row trigger and the lock order; concurrency tests on real PostgreSQL for same-slot requests and for concurrent reassignments; browser test for plan, mark Done and view Today.
- **Checks:**
  - Planning returns 201 for a valid follow-up; 403 for a manager; 404 for another salesperson's lead (AC3.1.1, AC3.1.4, AC3.1.5).
  - A past time, including equal to the current Dhaka minute with seconds ignored, returns 422 naming `scheduled_at` (AC3.2.1 to AC3.2.4).
  - A clash returns 409 naming the existing follow-up, for Calls and Meetings alike; two simultaneous requests produce one 201 and one 409 (AC3.3.1, AC3.3.2, AC3.3.4).
  - Done needs a non-empty outcome; cancel needs a non-empty reason; each returns 422 when empty (AC3.4.2, AC3.5.2).
  - Any change to a Done or Cancelled follow-up returns 409 and the database refuses a direct change (AC3.6.1, AC3.6.2, AC3.6.4).
  - Reschedule keeps the history of old and new values; an Overdue follow-up moves only to a future time; a follow-up does not clash with itself (AC3.7.1 to AC3.7.3).
  - FR5.4 (deferred from Epic 2, tracked here): a reassignment that clashes is refused in full with 409 naming every clash; no owner or follow-up changes on refusal; two concurrent reassignments produce one success and one 409 (AC3.8.2 to AC3.8.4; criteria CR-3.9, CR-3.10, CR-3.12).
  - FR5.5 (deferred from Epic 2, tracked here): Done and Cancelled follow-ups keep the original owner after a reassignment; only Planned follow-ups move (AC3.9.1 to AC3.9.3; criterion CR-3.11).
  - R-02: the salesperson clash response names only the ID and time of their own follow-up (AC3.3.5, first clause); the manager reassignment response names the conflicting follow-up's ID, time and owner (AC3.3.5, second clause, R-09). Two separate tests.
  - R-03: rescheduling a Cancelled follow-up returns 409 and leaves it unchanged (US3.6, additional criterion test).
  - R-05: a reassignment and a plan or reschedule that touch the same lead and receiving salesperson run in a serialised order; exactly one of them is applied and the other receives a consistent 409 or 201 (AC3.8.4, additional concurrency test).
  - Lock order is checked: lead row first, then follow-up rows by ascending id, then check and write (SRS 3.9).
- **Exit criteria:** every clash, concurrency and immutability test passes on the real database; FR5.4 and FR5.5 criteria CR-3.9 to CR-3.12 pass; the Epic 3 part of the coverage report meets its thresholds.
- **Evidence:** concurrency test output (run at least twice to show it is stable), API test report, and the list of database constraint tests.

### QA-3: Worklist and time gate (Epic 4)

- **Stories:** US4.1, US4.2, US4.3, US4.4
- **Requirements:** FR4.1, FR4.2, FR4.3, FR6.1, FR6.2, NFR4, NFR7, NFR9, A4, A6
- **Entry:** QA-2 passed.
- **Test layers:** Unit tests for the Dhaka day boundaries with fixed clock values (no database); API tests for the worklist and paging (good and bad input each); browser test for the worklist at 375 px with keyboard input.
- **Checks:**
  - Overdue, Today and Upcoming use the Dhaka calendar day; 23:59 and 00:00 Dhaka boundaries are tested (AC4.2.1, AC4.2.2).
  - Overdue shows only Planned follow-ups before today; Done and Cancelled do not appear (AC4.1.1, AC4.1.2, AC4.1.3).
  - A UTC instant of 17:30 on 18 December shows as 23:30 Dhaka (AC4.3.1).
  - With 120 items, page 1 has 50, page 3 has 20, and the order is stable (AC4.4.1 to AC4.4.3).
  - A page number beyond the last page returns an empty page or a clear 404 (AC4.4.4).
  - R-04: follow-ups with equal scheduled times are ordered by ascending ID, so the order is deterministic (NFR7, AC4.4.3).
- **Exit criteria:** boundary tests pass with fixed clock values; paging and order tests pass; the worklist browser test passes at 375 px.
- **Evidence:** unit test report with the clock values used, and the browser test report.

### QA-4: Numbers and history gate (Epic 5)

- **Stories:** US5.1, US5.2, US5.3, US5.4
- **Requirements:** FR7.1, FR7.2, FR8.1, FR8.2, FR4.1, FR6.2, BR9, BR10
- **Entry:** QA-3 passed.
- **Test layers:** Unit tests for the weekly window (no database); API tests for the team page and history (good and bad input each); database tests for the append-only triggers.
- **Checks:**
  - Team page shows the Overdue count per salesperson; a salesperson's request returns 403 (AC5.1.1, AC5.1.3).
  - Weekly window: Sunday 13 December 2026 00:00 included, Sunday 20 December 2026 00:00 excluded, Saturday counted, completion timestamp used (AC5.2.1 to AC5.2.5).
  - History shows entries in order with actor and time; a salesperson's request for another's lead returns 404 (AC5.3.1, AC5.3.2, AC5.3.5).
  - History edits and deletes are refused in the application and by the database (AC5.4.1 to AC5.4.4).
  - Each new action adds exactly one history entry and changes no earlier entry (AC5.4.5).
- **Exit criteria:** window and append-only tests pass; the team page and history API tests pass with good and bad input.
- **Evidence:** unit test report for the window dates, and the database trigger test output.

### QA-5: Release gate (all epics)

- **Stories:** all 27 (US1.1 to US5.4)
- **Requirements:** all 23 FR and all 11 NFR (coverage in user-stories.md section 3)
- **Entry:** QA-0 to QA-4 passed.
- **Checks:**
  - Every acceptance criterion (135) has at least one test named after it; the mapping is recorded in the test index.
  - Every requirement (23 FR, 11 NFR) has at least one passing test (SRS section 7).
  - Every API endpoint has one good-input and one bad-input test with status code and body checked.
  - Browser tests pass for the main flows: plan a follow-up, mark Done, view Today, reassign a lead.
  - Coverage: API at least 80%; web at least 65%; both reported.
  - `docker compose up` on a fresh clone starts every service; `make install`, `make test`, `make lint` and `make audit` pass.
  - No test is skipped or marked as always passing; no lint rule is switched off.
  - No secret, course material, `CONTEXT.md` or AI working file is in the tracked files (see the root `.gitignore`).
- **Exit criteria:** every check above passes. Any failure is fixed by the code or the test, never by lowering a threshold or removing a test.
- **Evidence:** the test index, the coverage reports, the Compose run log and the audit output.

## 3. Summary

| Checkpoint | Scope | Stories | Gate type |
|---|---|---|---|
| QA-0 | Set-up | US1.1, US1.6 | Foundation |
| QA-1 | Access and leads | US1.2 to US1.5, US2.1 to US2.4 | Epic 1 and 2 |
| QA-2 | Planning and lifecycle | US3.1 to US3.9 | Epic 3, includes FR5.4 and FR5.5 |
| QA-3 | Worklist and time | US4.1 to US4.4 | Epic 4 |
| QA-4 | Numbers and history | US5.1 to US5.4 | Epic 5 |
| QA-5 | Release | All 27 | Release |

## 4. Open Items

- OQ2: the detailed specification on another machine is not reviewed; the checkpoints may change when it is read.
- OQ3: WCAG level not set; no accessibility test level is claimed beyond NFR9.
- The test names are recorded in section 6 now, one per acceptance criterion. Names are final for this version; a name changes only with a new approved story.
- Implementation units: final from Units Generation (U1 to U5, one per epic). Section 6 and section 7 use those units.
- Test execution: none has run. Results and coverage numbers are recorded only at each gate.

## 5. Risk-Based Prioritization

Priority is the product of probability and impact, following the team's risk-based testing principle. Each priority has an order of work: P1 is built and tested first within its checkpoint and must pass before the checkpoint passes.

- **P1 (high):** access control and ownership, scheduling clash and concurrency, terminal immutability, append-only history, Dhaka boundaries, atomic reassignment. A failure would corrupt data, leak another salesperson's lead or break a business rule.
- **P2 (medium):** core flows with a clear error path: planning fields, Done, cancel, reschedule, worklist grouping, paging, team counts, history display.
- **P3 (low):** presentation and accessibility checks that do not change data: keyboard use, 375 px layout, plain-text labels, Bangla display.

| Priority | Stories |
|---|---|
| P1 | US1.1, US1.2, US1.3, US2.2, US2.3, US2.4, US3.2, US3.3, US3.6, US3.8, US3.9, US4.2, US5.2, US5.4 |
| P2 | US1.4, US1.6, US2.1, US3.1, US3.4, US3.5, US3.7, US4.1, US4.3, US4.4, US5.1, US5.3 |
| P3 | US1.5 |

## 6. Acceptance Criteria to Test Map

Every acceptance criterion (135) maps to at least one named test, its checkpoint, its test layer and its unit. Test names follow the team practice (named after the criterion); the name is the criterion's `Then` clause in snake case, truncated to nine words, prefixed by the story and criterion number. Extra tests for the six review findings are shown in the same row and in section 7.

| Criterion | Priority | Checkpoint | Test layer | Unit | Test name(s) |
|---|---|---|---|---|---|
| AC1.1.1 | P1 | QA-0 | Fresh-clone run; API health test | U1 (u1-foundation-access) | `us1_1_ac1_every_service_application_database_builds_and_starts`; `us1_1_ac1_r06_services_named_in_srs_healthy` |
| AC1.1.2 | P1 | QA-0 | Fresh-clone run; API health test | U1 (u1-foundation-access) | `us1_1_ac2_both_finish_without_any_manual_database_or_environment_setup` |
| AC1.1.3 | P1 | QA-0 | Fresh-clone run; API health test | U1 (u1-foundation-access) | `us1_1_ac3_seed_data_is_present_so_the_app_can_be` |
| AC1.1.4 | P1 | QA-0 | Fresh-clone run; API health test | U1 (u1-foundation-access) | `us1_1_ac4_the_schema_is_created_or_updated_by_migrations_only` |
| AC1.1.5 | P1 | QA-0 | Fresh-clone run; API health test | U1 (u1-foundation-access) | `us1_1_ac5_it_runs_locally_only_and_no_hosted_deployment_or` |
| AC1.2.1 | P1 | QA-1 | API; unit | U1 (u1-foundation-access) | `us1_2_ac1_i_am_signed_in_with_exactly_one_role_manager` |
| AC1.2.2 | P1 | QA-1 | API; unit | U1 (u1-foundation-access) | `us1_2_ac2_the_system_returns_401_and_i_stay_signed_out` |
| AC1.2.3 | P1 | QA-1 | API; unit | U1 (u1-foundation-access) | `us1_2_ac3_the_system_returns_401` |
| AC1.2.4 | P1 | QA-1 | API; unit | U1 (u1-foundation-access) | `us1_2_ac4_the_password_is_stored_as_a_hash_never_as` |
| AC1.2.5 | P1 | QA-1 | API; unit | U1 (u1-foundation-access) | `us1_2_ac5_no_password_or_token_appears_in_the_logs` |
| AC1.3.1 | P1 | QA-1 | API; unit | U1 (u1-foundation-access) | `us1_3_ac1_the_system_returns_404` |
| AC1.3.2 | P1 | QA-1 | API; unit | U1 (u1-foundation-access) | `us1_3_ac2_the_system_returns_it` |
| AC1.3.3 | P1 | QA-1 | API; unit | U1 (u1-foundation-access) | `us1_3_ac3_the_system_returns_403` |
| AC1.3.4 | P1 | QA-1 | API; unit | U1 (u1-foundation-access) | `us1_3_ac4_the_system_returns_403` |
| AC1.3.5 | P1 | QA-1 | API; unit | U1 (u1-foundation-access) | `us1_3_ac5_the_check_is_done_on_the_server_and_cannot` |
| AC1.4.1 | P2 | QA-1 | API | U1 (u1-foundation-access) | `us1_4_ac1_the_system_returns_422_naming_each_bad_field` |
| AC1.4.2 | P2 | QA-1 | API | U1 (u1-foundation-access) | `us1_4_ac2_the_system_returns_409_with_a_clear_message` |
| AC1.4.3 | P2 | QA-1 | API | U1 (u1-foundation-access) | `us1_4_ac3_every_input_is_checked_on_the_server_not_only` |
| AC1.4.4 | P2 | QA-1 | API | U1 (u1-foundation-access) | `us1_4_ac4_no_stack_trace_reaches_the_user` |
| AC1.4.5 | P2 | QA-1 | API | U1 (u1-foundation-access) | `us1_4_ac5_the_response_body_is_checked_in_the_api_test` |
| AC1.5.1 | P3 | QA-1 | Browser (Playwright) | U1 (u1-foundation-access) | `us1_5_ac1_i_can_log_in_and_reach_every_main_page` |
| AC1.5.2 | P3 | QA-1 | Browser (Playwright) | U1 (u1-foundation-access) | `us1_5_ac2_it_is_readable_and_no_content_is_cut_off` |
| AC1.5.3 | P3 | QA-1 | Browser (Playwright) | U1 (u1-foundation-access) | `us1_5_ac3_it_is_plain_text_with_no_decorative_text` |
| AC1.5.4 | P3 | QA-1 | Browser (Playwright) | U1 (u1-foundation-access) | `us1_5_ac4_the_name_is_shown_unchanged` |
| AC1.5.5 | P3 | QA-1 | API; unit | U1 (u1-foundation-access) | `test_ac1_5_5_a_bangla_note_is_found_by_search_and_its_lead_is_listed` |
| AC1.6.1 | P2 | QA-0 | Coverage and tooling report | U1 (u1-foundation-access) | `us1_6_ac1_it_writes_a_coverage_report_for_the_api_and` |
| AC1.6.2 | P2 | QA-0 | Coverage and tooling report | U1 (u1-foundation-access) | `us1_6_ac2_it_is_at_least_80_line_coverage` |
| AC1.6.3 | P2 | QA-0 | Coverage and tooling report | U1 (u1-foundation-access) | `us1_6_ac3_it_is_at_least_65_line_coverage` |
| AC1.6.4 | P2 | QA-0 | Coverage and tooling report | U1 (u1-foundation-access) | `us1_6_ac4_no_secret_is_committed_and_env_example_lists_every` |
| AC1.6.5 | P2 | QA-0 | Coverage and tooling report | U1 (u1-foundation-access) | `us1_6_ac5_they_hold_no_password_token_or_personal_data` |
| AC2.1.1 | P2 | QA-1 | API | U2 (u2-leads-assignment) | `us2_1_ac1_the_lead_is_saved_with_that_owner` |
| AC2.1.2 | P2 | QA-1 | API | U2 (u2-leads-assignment) | `us2_1_ac2_the_system_keeps_exactly_one_owner` |
| AC2.1.3 | P2 | QA-1 | API | U2 (u2-leads-assignment) | `us2_1_ac3_the_system_returns_422_naming_the_field_assignee` |
| AC2.1.4 | P2 | QA-1 | API | U2 (u2-leads-assignment) | `us2_1_ac4_the_creation_is_recorded_with_my_name_and_the` |
| AC2.1.5 | P2 | QA-1 | API | U2 (u2-leads-assignment) | `us2_1_ac5_the_owner_s_name_is_shown` |
| AC2.2.1 | P1 | QA-1 | API | U2 (u2-leads-assignment) | `us2_2_ac1_the_system_returns_403` |
| AC2.2.2 | P1 | QA-1 | API | U2 (u2-leads-assignment) | `us2_2_ac2_no_lead_was_created` |
| AC2.2.3 | P1 | QA-1 | API | U2 (u2-leads-assignment) | `us2_2_ac3_the_system_does_not_offer_it` |
| AC2.2.4 | P1 | QA-1 | API | U2 (u2-leads-assignment) | `us2_2_ac4_the_body_names_the_refusal_and_not_a_stack` |
| AC2.2.5 | P1 | QA-1 | API | U2 (u2-leads-assignment) | `us2_2_ac5_both_return_403_and_the_body_is_checked` |
| AC2.3.1 | P1 | QA-1 | API; concurrency (PostgreSQL) | U2 (u2-leads-assignment) | `us2_3_ac1_the_new_owner_is_stored_and_the_change_is` |
| AC2.3.2 | P1 | QA-1 | API; concurrency (PostgreSQL) | U2 (u2-leads-assignment) | `us2_3_ac2_the_system_returns_422_naming_assignee` |
| AC2.3.3 | P1 | QA-1 | API; concurrency (PostgreSQL) | U2 (u2-leads-assignment) | `us2_3_ac3_the_reassignment_succeeds` |
| AC2.3.4 | P1 | QA-1 | API; concurrency (PostgreSQL) | U2 (u2-leads-assignment) | `us2_3_ac4_the_system_refuses_it`; `us2_3_ac4_r01_manager_target_422_names_assignee` |
| AC2.3.5 | P1 | QA-1 | API; concurrency (PostgreSQL) | U2 (u2-leads-assignment) | `us2_3_ac5_the_lead_row_is_locked_and_only_one_owner`; `us2_3_ac5_r01_second_change_409_sees_new_owner` |
| AC2.4.1 | P1 | QA-1 | API | U2 (u2-leads-assignment) | `us2_4_ac1_i_see_only_leads_i_own` |
| AC2.4.2 | P1 | QA-1 | API | U2 (u2-leads-assignment) | `us2_4_ac2_i_see_all_leads` |
| AC2.4.3 | P1 | QA-1 | API | U2 (u2-leads-assignment) | `us2_4_ac3_the_system_returns_404` |
| AC2.4.4 | P1 | QA-1 | API | U2 (u2-leads-assignment) | `us2_4_ac4_the_lead_appears_for_me` |
| AC2.4.5 | P1 | QA-1 | API | U2 (u2-leads-assignment) | `us2_4_ac5_the_lead_no_longer_appears_for_me` |
| AC3.1.1 | P2 | QA-2 | API | U3 (u3-planning-lifecycle) | `us3_1_ac1_the_follow_up_is_saved_as_planned` |
| AC3.1.2 | P2 | QA-2 | API | U3 (u3-planning-lifecycle) | `us3_1_ac2_the_follow_up_is_saved_as_planned_with_the` |
| AC3.1.3 | P2 | QA-2 | API | U3 (u3-planning-lifecycle) | `us3_1_ac3_the_system_returns_422_naming_the_note_field` |
| AC3.1.4 | P2 | QA-2 | API | U3 (u3-planning-lifecycle) | `us3_1_ac4_the_system_returns_403` |
| AC3.1.5 | P2 | QA-2 | API | U3 (u3-planning-lifecycle) | `us3_1_ac5_the_system_returns_404` |
| AC3.2.1 | P1 | QA-2 | Unit; API | U3 (u3-planning-lifecycle) | `us3_2_ac1_the_system_returns_422_naming_scheduled_at` |
| AC3.2.2 | P1 | QA-2 | Unit; API | U3 (u3-planning-lifecycle) | `us3_2_ac2_the_system_returns_422_because_seconds_are_ignored_and` |
| AC3.2.3 | P1 | QA-2 | Unit; API | U3 (u3-planning-lifecycle) | `us3_2_ac3_the_follow_up_is_saved` |
| AC3.2.4 | P1 | QA-2 | Unit; API | U3 (u3-planning-lifecycle) | `us3_2_ac4_the_system_returns_422_naming_scheduled_at` |
| AC3.2.5 | P1 | QA-2 | Unit; API | U3 (u3-planning-lifecycle) | `us3_2_ac5_the_dhaka_time_is_used_for_the_check` |
| AC3.3.1 | P1 | QA-2 | Database; concurrency (PostgreSQL); API | U3 (u3-planning-lifecycle) | `us3_3_ac1_the_system_returns_409_naming_the_existing_follow_up` |
| AC3.3.2 | P1 | QA-2 | Database; concurrency (PostgreSQL); API | U3 (u3-planning-lifecycle) | `us3_3_ac2_the_system_returns_409_because_calls_and_meetings_clash` |
| AC3.3.3 | P1 | QA-2 | Database; concurrency (PostgreSQL); API | U3 (u3-planning-lifecycle) | `us3_3_ac3_the_system_saves_it_because_the_rule_compares_the` |
| AC3.3.4 | P1 | QA-2 | Database; concurrency (PostgreSQL); API | U3 (u3-planning-lifecycle) | `us3_3_ac4_exactly_one_returns_201_and_the_other_returns_409` |
| AC3.3.5 | P1 | QA-2 | Database; concurrency (PostgreSQL); API | U3 (u3-planning-lifecycle) | `us3_3_ac5a_r02_salesperson_clash_409_names_own_id_time`; `us3_3_ac5b_r02_manager_reassign_clash_409_names_id_time_owner` |
| AC3.4.1 | P2 | QA-2 | API | U3 (u3-planning-lifecycle) | `us3_4_ac1_it_becomes_done_and_the_outcome_is_saved` |
| AC3.4.2 | P2 | QA-2 | API | U3 (u3-planning-lifecycle) | `us3_4_ac2_the_system_returns_422_naming_the_outcome_field` |
| AC3.4.3 | P2 | QA-2 | API | U3 (u3-planning-lifecycle) | `us3_4_ac3_the_completion_time_is_recorded` |
| AC3.4.4 | P2 | QA-2 | API | U3 (u3-planning-lifecycle) | `us3_4_ac4_the_system_returns_403` |
| AC3.4.5 | P2 | QA-2 | API | U3 (u3-planning-lifecycle) | `us3_4_ac5_a_done_entry_with_the_outcome_and_my_name` |
| AC3.5.1 | P2 | QA-2 | API | U3 (u3-planning-lifecycle) | `us3_5_ac1_it_becomes_cancelled_and_the_reason_is_saved` |
| AC3.5.2 | P2 | QA-2 | API | U3 (u3-planning-lifecycle) | `us3_5_ac2_the_system_returns_422_naming_the_reason_field` |
| AC3.5.3 | P2 | QA-2 | API | U3 (u3-planning-lifecycle) | `us3_5_ac3_it_is_no_longer_listed_as_overdue_today_or` |
| AC3.5.4 | P2 | QA-2 | API | U3 (u3-planning-lifecycle) | `us3_5_ac4_the_system_returns_403` |
| AC3.5.5 | P2 | QA-2 | API | U3 (u3-planning-lifecycle) | `us3_5_ac5_a_cancelled_entry_with_the_reason_and_my_name` |
| AC3.6.1 | P1 | QA-2 | Database trigger; API | U3 (u3-planning-lifecycle) | `us3_6_ac1_the_system_returns_409_and_the_outcome_is_unchanged` |
| AC3.6.2 | P1 | QA-2 | Database trigger; API | U3 (u3-planning-lifecycle) | `us3_6_ac2_the_system_returns_409_and_the_reason_is_unchanged` |
| AC3.6.3 | P1 | QA-2 | Database trigger; API | U3 (u3-planning-lifecycle) | `us3_6_ac3_the_system_returns_409`; `us3_6_ac3_r03_reschedule_cancelled_409_unchanged` |
| AC3.6.4 | P1 | QA-2 | Database trigger; API | U3 (u3-planning-lifecycle) | `us3_6_ac4_the_database_refuses_the_change` |
| AC3.6.5 | P1 | QA-2 | Database trigger; API | U3 (u3-planning-lifecycle) | `us3_6_ac5_none_is_offered_on_a_done_or_cancelled_follow` |
| AC3.7.1 | P2 | QA-2 | Unit; API | U3 (u3-planning-lifecycle) | `us3_7_ac1_the_new_time_is_saved_and_the_history_keeps` |
| AC3.7.2 | P2 | QA-2 | Unit; API | U3 (u3-planning-lifecycle) | `us3_7_ac2_the_system_returns_422_naming_scheduled_at_r_10` |
| AC3.7.3 | P2 | QA-2 | Unit; API | U3 (u3-planning-lifecycle) | `us3_7_ac3_the_follow_up_is_not_refused_as_a_clash` |
| AC3.7.4 | P2 | QA-2 | Unit; API | U3 (u3-planning-lifecycle) | `us3_7_ac4_the_system_returns_409_naming_the_other_follow_up` |
| AC3.7.5 | P2 | QA-2 | Unit; API | U3 (u3-planning-lifecycle) | `us3_7_ac5_a_rescheduled_entry_shows_the_old_and_new_dhaka` |
| AC3.8.1 | P1 | QA-2 | Concurrency (PostgreSQL); API | U3 (u3-planning-lifecycle) | `us3_8_ac1_all_its_planned_follow_ups_move_to_the_new` |
| AC3.8.2 | P1 | QA-2 | Concurrency (PostgreSQL); API | U3 (u3-planning-lifecycle) | `us3_8_ac2_the_system_returns_409_names_that_clash_with_its` |
| AC3.8.3 | P1 | QA-2 | Concurrency (PostgreSQL); API | U3 (u3-planning-lifecycle) | `us3_8_ac3_the_409_names_every_clash_and_no_follow_up` |
| AC3.8.4 | P1 | QA-2 | Concurrency (PostgreSQL); API | U3 (u3-planning-lifecycle) | `us3_8_ac4_one_succeeds_and_the_other_returns_409_cr_3`; `us3_8_ac4_r05_reassign_versus_reschedule_serialised` |
| AC3.8.5 | P1 | QA-2 | Concurrency (PostgreSQL); API | U3 (u3-planning-lifecycle) | `us3_8_ac5_no_reassignment_entry_is_recorded_for_the_refused_change` |
| AC3.9.1 | P1 | QA-2 | Database; API | U3 (u3-planning-lifecycle) | `us3_9_ac1_the_done_follow_up_keeps_the_original_salesperson_cr` |
| AC3.9.2 | P1 | QA-2 | Database; API | U3 (u3-planning-lifecycle) | `us3_9_ac2_the_cancelled_follow_up_keeps_the_original_salesperson_cr` |
| AC3.9.3 | P1 | QA-2 | Database; API | U3 (u3-planning-lifecycle) | `us3_9_ac3_only_the_planned_follow_ups_move` |
| AC3.9.4 | P1 | QA-2 | Database; API | U3 (u3-planning-lifecycle) | `us3_9_ac4_it_shows_the_original_salesperson_s_name` |
| AC3.9.5 | P1 | QA-2 | Database; API | U3 (u3-planning-lifecycle) | `us3_9_ac5_the_done_follow_up_is_recorded_under_the_new` |
| AC4.1.1 | P2 | QA-3 | API | U4 (u4-worklist-time) | `us4_1_ac1_it_appears_in_overdue` |
| AC4.1.2 | P2 | QA-3 | API | U4 (u4-worklist-time) | `us4_1_ac2_it_does_not_appear_in_overdue` |
| AC4.1.3 | P2 | QA-3 | API | U4 (u4-worklist-time) | `us4_1_ac3_it_does_not_appear` |
| AC4.1.4 | P2 | QA-3 | API | U4 (u4-worklist-time) | `us4_1_ac4_the_overdue_list_is_empty_and_says_so_in` |
| AC4.1.5 | P2 | QA-3 | API | U4 (u4-worklist-time) | `us4_1_ac5_i_can_reschedule_it_to_a_future_time_or` |
| AC4.2.1 | P1 | QA-3 | Unit (fixed clock) | U4 (u4-worklist-time) | `us4_2_ac1_a_follow_up_dated_20_december_appears_in_today` |
| AC4.2.2 | P1 | QA-3 | Unit (fixed clock) | U4 (u4-worklist-time) | `us4_2_ac2_a_follow_up_dated_20_december_appears_in_upcoming` |
| AC4.2.3 | P1 | QA-3 | Unit (fixed clock) | U4 (u4-worklist-time) | `us4_2_ac3_it_appears_in_upcoming` |
| AC4.2.4 | P1 | QA-3 | Unit (fixed clock) | U4 (u4-worklist-time) | `us4_2_ac4_the_lists_are_judged_on_the_new_dhaka_day` |
| AC4.2.5 | P1 | QA-3 | Unit (fixed clock) | U4 (u4-worklist-time) | `us4_2_ac5_weekend_follow_ups_appear_in_their_day_s_list` |
| AC4.3.1 | P2 | QA-3 | Unit; API | U4 (u4-worklist-time) | `us4_3_ac1_it_shows_23_30_on_18_december_in_dhaka` |
| AC4.3.2 | P2 | QA-3 | Unit; API | U4 (u4-worklist-time) | `us4_3_ac2_it_is_labelled_or_shown_in_dhaka_time_utc` |
| AC4.3.3 | P2 | QA-3 | Unit; API | U4 (u4-worklist-time) | `us4_3_ac3_it_is_stored_in_utc` |
| AC4.3.4 | P2 | QA-3 | Unit; API | U4 (u4-worklist-time) | `us4_3_ac4_dhaka_time_shows_utc_6_with_no_change_a4` |
| AC4.3.5 | P2 | QA-3 | Unit; API | U4 (u4-worklist-time) | `us4_3_ac5_their_times_are_also_in_dhaka_time` |
| AC4.4.1 | P2 | QA-3 | API | U4 (u4-worklist-time) | `us4_4_ac1_it_shows_50_items` |
| AC4.4.2 | P2 | QA-3 | API | U4 (u4-worklist-time) | `us4_4_ac2_it_shows_20_items` |
| AC4.4.3 | P2 | QA-3 | API | U4 (u4-worklist-time) | `us4_4_ac3_the_order_is_the_same_both_times_sorted_by`; `us4_4_ac3_r04_equal_times_ordered_by_id` |
| AC4.4.4 | P2 | QA-3 | API | U4 (u4-worklist-time) | `us4_4_ac4_the_system_returns_an_empty_page_or_a_clear` |
| AC4.4.5 | P2 | QA-3 | API | U4 (u4-worklist-time) | `us4_4_ac5_page_1_is_shown` |
| AC5.1.1 | P2 | QA-4 | API | U5 (u5-numbers-history) | `us5_1_ac1_each_salesperson_s_overdue_count_is_shown` |
| AC5.1.2 | P2 | QA-4 | API | U5 (u5-numbers-history) | `us5_1_ac2_the_count_shows_zero` |
| AC5.1.3 | P2 | QA-4 | API | U5 (u5-numbers-history) | `us5_1_ac3_the_system_returns_403` |
| AC5.1.4 | P2 | QA-4 | API | U5 (u5-numbers-history) | `us5_1_ac4_it_no_longer_counts_as_overdue` |
| AC5.1.5 | P2 | QA-4 | API | U5 (u5-numbers-history) | `us5_1_ac5_the_status_code_and_body_are_checked` |
| AC5.2.1 | P1 | QA-4 | Unit (fixed clock) | U5 (u5-numbers-history) | `us5_2_ac1_the_window_runs_from_sunday_13_december_2026_00` |
| AC5.2.2 | P1 | QA-4 | Unit (fixed clock) | U5 (u5-numbers-history) | `us5_2_ac2_it_is_counted_in_the_window` |
| AC5.2.3 | P1 | QA-4 | Unit (fixed clock) | U5 (u5-numbers-history) | `us5_2_ac3_it_is_not_counted_in_the_current_window` |
| AC5.2.4 | P1 | QA-4 | Unit (fixed clock) | U5 (u5-numbers-history) | `us5_2_ac4_it_is_counted_because_every_day_counts` |
| AC5.2.5 | P1 | QA-4 | Unit (fixed clock) | U5 (u5-numbers-history) | `us5_2_ac5_it_is_counted_in_the_window_of_its_completion` |
| AC5.3.1 | P2 | QA-4 | API | U5 (u5-numbers-history) | `us5_3_ac1_the_entries_appear_in_the_order_they_happened` |
| AC5.3.2 | P2 | QA-4 | API | U5 (u5-numbers-history) | `us5_3_ac2_it_shows_the_acting_user_and_the_time` |
| AC5.3.3 | P2 | QA-4 | API | U5 (u5-numbers-history) | `us5_3_ac3_it_shows_the_owner_it_moved_from_and_to` |
| AC5.3.4 | P2 | QA-4 | API | U5 (u5-numbers-history) | `us5_3_ac4_the_outcome_reason_or_old_and_new_time_is` |
| AC5.3.5 | P2 | QA-4 | API | U5 (u5-numbers-history) | `us5_3_ac5_the_system_returns_404` |
| AC5.4.1 | P1 | QA-4 | Database trigger; API | U5 (u5-numbers-history) | `us5_4_ac1_the_system_refuses_the_change` |
| AC5.4.2 | P1 | QA-4 | Database trigger; API | U5 (u5-numbers-history) | `us5_4_ac2_the_system_refuses_the_deletion` |
| AC5.4.3 | P1 | QA-4 | Database trigger; API | U5 (u5-numbers-history) | `us5_4_ac3_the_database_refuses_the_change` |
| AC5.4.4 | P1 | QA-4 | Database trigger; API | U5 (u5-numbers-history) | `us5_4_ac4_the_database_refuses_the_deletion` |
| AC5.4.5 | P1 | QA-4 | Database trigger; API | U5 (u5-numbers-history) | `us5_4_ac5_exactly_one_new_history_entry_is_added_and_no` |

Count: 135 criteria, 135 rows. Every criterion has at least one test name.

## 7. Product-Lead Review Findings (R-01 to R-06)

The six minor findings were accepted as recorded risk at approval. Version 1.1 closes them at test level only. The approved stories are not changed; each finding gets a named test that checks the stated behaviour.

| Finding | Where | Gap in the story | Test added (name) | Checkpoint | Unit |
|---|---|---|---|---|---|
| R-01 | AC2.3.4, AC2.3.5 | No status code; concurrent result not stated | `us2_3_ac4_r01_manager_target_422_names_assignee`; `us2_3_ac5_r01_second_change_409_sees_new_owner` | QA-1 | U2 (u2-leads-assignment) |
| R-02 | AC3.3.5 | Two clauses in one criterion | `us3_3_ac5a_r02_salesperson_clash_409_names_own_id_time`; `us3_3_ac5b_r02_manager_reassign_clash_409_names_id_time_owner` | QA-2 | U3 (u3-planning-lifecycle) |
| R-03 | US3.6 | Reschedule of a Cancelled follow-up not covered | `us3_6_ac3_r03_reschedule_cancelled_409_unchanged` | QA-2 | U3 (u3-planning-lifecycle) |
| R-04 | AC4.4.3 | No tie-break for equal scheduled times (NFR7) | `us4_4_ac3_r04_equal_times_ordered_by_id` | QA-3 | U4 (u4-worklist-time) |
| R-05 | AC3.8.4 | Reassignment versus plan or reschedule not covered | `us3_8_ac4_r05_reassign_versus_reschedule_serialised` | QA-2 | U3 (u3-planning-lifecycle) |
| R-06 | AC1.1.1 | Service names differ from the SRS | `us1_1_ac1_r06_services_named_in_srs_healthy` | QA-0 | U1 (u1-foundation-access) |

Business rule for R-02: the salesperson response may name only their own conflicting follow-up; the manager response names the conflicting follow-up's ID, time and owner (R-09). No change to the business rule itself.
