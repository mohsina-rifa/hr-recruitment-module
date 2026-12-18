# CRM Project 2, Sales Follow-ups: QA Checkpoints

BMAD agent: Test Architect and Quality Advisor (Quinn)
Status: version 1.0, drafted for user review. Built from the approved SRS (version 1.1, section 7 verification table), the approved epics (version 1.1), and the user stories (version 1.0, 27 stories and 135 acceptance criteria, approved on the user's instruction of 2026-12-19). No requirement ID is added. Test naming follows the team practice: every acceptance criterion and edge case has at least one test named after it.

## Change Log

| Date | Version | Description | Author |
|---|---|---|---|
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
  - `docker compose up` builds and starts every service from a fresh clone (US1.1 AC1).
  - `make install` and `make test` finish with no manual database or environment step (US1.1 AC2).
  - Seed data is present on first start (US1.1 AC3).
  - Schema changes apply through migrations only (US1.1 AC4).
  - Coverage report is written for API and web; API at least 80%, web at least 65% (US1.6 AC1 to AC3).
  - No secret is committed; `.env.example` lists every setting with fake values (US1.6 AC4).
  - Logs hold no password, token or personal data (US1.6 AC5).
- **Exit criteria:** every check above passes; `make lint` and `make audit` report no errors and no high or critical package issue.
- **Evidence:** the test command output, the coverage report paths, and the audit output, recorded in the implementation notes.

### QA-1: Access and leads gate (Epic 1 remainder and Epic 2)

- **Stories:** US1.2, US1.3, US1.4, US1.5, US2.1, US2.2, US2.3, US2.4
- **Requirements:** A1, A2, FR1.1, FR1.2, FR5.1, FR5.2, FR5.3, NFR2, NFR3, NFR8, NFR9, NFR10
- **Entry:** QA-0 passed.
- **Test layers:** API tests for login, lead create, lead list and reassignment (good and bad input each); unit tests for role and owner rules; a concurrency test for two simultaneous lead owner changes; browser test for keyboard-only login and the 375 px layout.
- **Checks:**
  - Login returns 401 for bad or missing credentials; passwords are stored hashed (US1.2 AC2 to AC4).
  - Another salesperson's record returns 404; a manager's salesperson-only action returns 403 (US1.3 AC1, AC4).
  - Bad input returns 422 naming the field; a conflict returns 409; no stack trace reaches the user (US1.4 AC1, AC2, AC4).
  - Bangla and English names are stored and listed unchanged (US1.5 AC4, AC5).
  - A salesperson's create returns 403 and creates no lead (US2.2 AC1, AC2).
  - Reassigning to the current owner returns 422 naming `assignee`; a reassignment with no follow-ups succeeds and writes history (US2.3 AC2, AC3).
  - Two simultaneous owner changes produce one applied change and one consistent result (US2.3 AC5).
  - Lead list is scoped by role (US2.4 AC1 to AC5).
- **Exit criteria:** every test named after these criteria passes; the 404 and 403 paths are checked in the body as well as the status.
- **Evidence:** API test report and browser test report for the login and layout flows.

### QA-2: Follow-up planning and lifecycle gate (Epic 3)

- **Stories:** US3.1 to US3.9
- **Requirements:** FR2.1, FR2.2, FR2.3, FR3.1, FR3.2, FR3.3, FR3.4, FR5.4, FR5.5, FR8.1, NFR1, A3, A4, A5, R-09, R-10
- **Entry:** QA-1 passed.
- **Test layers:** Unit tests for the clash, past-time and Overdue rules (no database); API tests for plan, Done, cancel and reschedule (good and bad input each); database tests for the partial unique index, the locked-row trigger and the lock order; concurrency tests on real PostgreSQL for same-slot requests and for concurrent reassignments; browser test for plan, mark Done and view Today.
- **Checks:**
  - Planning returns 201 for a valid follow-up; 403 for a manager; 404 for another salesperson's lead (US3.1 AC1, AC4, AC5).
  - A past time, including equal to the current Dhaka minute with seconds ignored, returns 422 naming `scheduled_at` (US3.2 AC1 to AC4).
  - A clash returns 409 naming the existing follow-up, for Calls and Meetings alike; two simultaneous requests produce one 201 and one 409 (US3.3 AC1, AC2, AC4).
  - Done needs a non-empty outcome; cancel needs a non-empty reason; each returns 422 when empty (US3.4 AC2, US3.5 AC2).
  - Any change to a Done or Cancelled follow-up returns 409 and the database refuses a direct change (US3.6 AC1, AC2, AC4).
  - Reschedule keeps the history of old and new values; an Overdue follow-up moves only to a future time; a follow-up does not clash with itself (US3.7 AC1 to AC3).
  - FR5.4 (deferred from Epic 2, tracked here): a reassignment that clashes is refused in full with 409 naming every clash; no owner or follow-up changes on refusal; two concurrent reassignments produce one success and one 409 (US3.8 AC2 to AC4; criteria CR-3.9, CR-3.10, CR-3.12).
  - FR5.5 (deferred from Epic 2, tracked here): Done and Cancelled follow-ups keep the original owner after a reassignment; only Planned follow-ups move (US3.9 AC1 to AC3; criterion CR-3.11).
  - Lock order is checked: lead row first, then follow-up rows by ascending id, then check and write (SRS 3.9).
- **Exit criteria:** every clash, concurrency and immutability test passes on the real database; FR5.4 and FR5.5 criteria CR-3.9 to CR-3.12 pass; the Epic 3 part of the coverage report meets its thresholds.
- **Evidence:** concurrency test output (run at least twice to show it is stable), API test report, and the list of database constraint tests.

### QA-3: Worklist and time gate (Epic 4)

- **Stories:** US4.1, US4.2, US4.3, US4.4
- **Requirements:** FR4.1, FR4.2, FR4.3, FR6.1, FR6.2, NFR4, NFR7, NFR9, A4, A6
- **Entry:** QA-2 passed.
- **Test layers:** Unit tests for the Dhaka day boundaries with fixed clock values (no database); API tests for the worklist and paging (good and bad input each); browser test for the worklist at 375 px with keyboard input.
- **Checks:**
  - Overdue, Today and Upcoming use the Dhaka calendar day; 23:59 and 00:00 Dhaka boundaries are tested (US4.2 AC1, AC2).
  - Overdue shows only Planned follow-ups before today; Done and Cancelled do not appear (US4.1 AC1, AC2, AC3).
  - A UTC instant of 17:30 on 18 December shows as 23:30 Dhaka (US4.3 AC1).
  - With 120 items, page 1 has 50, page 3 has 20, and the order is stable (US4.4 AC1 to AC3).
  - A page number beyond the last page returns an empty page or a clear 404 (US4.4 AC4).
- **Exit criteria:** boundary tests pass with fixed clock values; paging and order tests pass; the worklist browser test passes at 375 px.
- **Evidence:** unit test report with the clock values used, and the browser test report.

### QA-4: Numbers and history gate (Epic 5)

- **Stories:** US5.1, US5.2, US5.3, US5.4
- **Requirements:** FR7.1, FR7.2, FR8.1, FR8.2, FR4.1, FR6.2, BR9, BR10
- **Entry:** QA-3 passed.
- **Test layers:** Unit tests for the weekly window (no database); API tests for the team page and history (good and bad input each); database tests for the append-only triggers.
- **Checks:**
  - Team page shows the Overdue count per salesperson; a salesperson's request returns 403 (US5.1 AC1, AC3).
  - Weekly window: Sunday 13 December 2026 00:00 included, Sunday 20 December 2026 00:00 excluded, Saturday counted, completion timestamp used (US5.2 AC1 to AC5).
  - History shows entries in order with actor and time; a salesperson's request for another's lead returns 404 (US5.3 AC1, AC2, AC5).
  - History edits and deletes are refused in the application and by the database (US5.4 AC1 to AC4).
  - Each new action adds exactly one history entry and changes no earlier entry (US5.4 AC5).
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
- The exact test names are recorded during Construction, one per acceptance criterion.
