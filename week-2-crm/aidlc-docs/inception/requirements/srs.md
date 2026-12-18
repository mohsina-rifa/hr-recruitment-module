# CRM Project 2, Sales Follow-ups: Software Requirements Specification (SRS)

BMAD agent: Architect (Winston)
Status: version 1.1, approved by the user (2026-12-18) with four clarifications recorded in sections 3.9, 2.3 and NFR5. The personas follow in the next step.
Requirement IDs are used exactly as they are in `requirements.md`. No ID is added, removed or renumbered in this document.

## Change Log

| Date | Version | Description | Author |
|---|---|---|---|
| 2026-12-18 | 1.0 | First SRS from the approved requirements, BRD and PRD. Specifies database-enforced rules, API contract, access rules, time rules, statistics and history. Architect checklist run once. | Architect (Winston) |
| 2026-12-18 | 1.1 | Approved by the user with four clarifications: consistent lock ordering across scheduling, rescheduling and reassignment (3.9); minute normalization before conflict checks (3.9); `make install` and `make test` need no manual database or environment setup (NFR5); dependency versions pinned compatibly during Foundation (2.3). No requirement ID added or changed. | Architect (Winston) |

## 1. Introduction

### 1.1 Purpose

This SRS states how the system must behave, how it is verified, and which technical rules must hold. It is the input to the personas, epics, user stories, QA checkpoints and the Architect's design. It does not restate the business goals; they are in the BRD and PRD.

### 1.2 Scope

The system is one web application with a REST API, a PostgreSQL database and a simple screen. It lets Acme Tees salespeople plan, complete, cancel and reschedule calls and meetings on their own leads, and lets managers create, assign and reassign leads and view team numbers and lead histories. Out of scope: automatic assignment, teams, SMS, email, quotations, lead notes, corrections to terminal follow-ups, and hosted deployment or CI (C2).

### 1.3 Definitions

| Term | Meaning |
|---|---|
| Lead | A prospective customer record with exactly one owner (a salesperson) at any time |
| Follow-up | A planned Call or Meeting on a lead, with a Dhaka date and start minute |
| Planned | Open follow-up state. Only Planned follow-ups can be changed by the owner |
| Done | Terminal state with a non-empty outcome. Locked |
| Cancelled | Terminal state with a non-empty reason. Locked |
| Overdue | A Planned follow-up whose Dhaka date is before today's Dhaka date |
| Today | A Planned follow-up whose Dhaka date is today's Dhaka date, at any hour |
| Upcoming | A Planned follow-up whose Dhaka date is after today's Dhaka date |
| Dhaka day | A calendar day in Asia/Dhaka (UTC+6, no daylight saving), starting at 00:00 |
| Weekly window | Sunday 00:00:00 to the following Sunday 00:00:00 (exclusive), Dhaka time, that contains the current Dhaka date |
| Clash | Two Planned follow-ups of the same owner with the same Dhaka date and start minute |
| Acting user | The authenticated user who makes a request |

### 1.4 References

- `requirements.md` (FR1 to FR8, NFR1 to NFR11, C1 to C5, A1 to A6), approved with R-09 and R-10.
- `brd.md` (BR1 to BR10).
- `prd.md` version 1.1 (goals, MVP scope, epic list, section 7.1 stack).
- Course paper "Project 2, Sales Follow-ups" (eight requirements, the baseline).

## 2. Overall Description

### 2.1 Users and roles

- **Salesperson**: plans, marks Done, cancels and reschedules follow-ups on own leads only. Sees only own leads and follow-ups. Cannot create leads (FR1.2, FR2.1, FR5.1).
- **Manager**: creates, assigns and reassigns leads; views all leads, follow-ups and team numbers. Does not plan, complete, cancel or reschedule follow-ups (FR1.1, FR5.2, FR5.3, FR7.1).

Each user has one role, Manager or Salesperson (A1).

### 2.2 Operating environment

- Local execution only (C2). One command starts the stack (NFR5).
- Services: one Django application (API, templates, static files) and one PostgreSQL 17 database. No other service is required by these requirements.

### 2.3 Constraints

- C1 to C5 as in `requirements.md`. The stack is fixed by the approved PRD section 7.1.
- Dependency versions must be mutually compatible and are pinned in the lock files during Foundation implementation (Epic 1), not before. Section 7 of `../application-design/architecture-diagram.md` names the packages.
- Times are stored in UTC and shown in Dhaka time (NFR4, A4).

## 3. Functional Requirements

Each requirement is written with its pass or fail condition. The acceptance test for each is listed in section 7.

### 3.1 Leads (FR1)

- **FR1.1** A manager creates a lead and assigns it to exactly one salesperson. A lead has exactly one owner at any time. Pass: the lead exists with one owner; a second owner is never stored.
- **FR1.2** A salesperson cannot create a lead. Fail: the request returns 403, and no lead is created.

### 3.2 Planning a follow-up (FR2)

- **FR2.1** The lead's owner plans a follow-up with a type (Call or Meeting), a Dhaka date, a start time and a non-empty note. A new follow-up starts as Planned. A manager's request returns 403. Another salesperson's request returns 404.
- **FR2.2** A follow-up whose Dhaka date and start time are equal to or earlier than the current Dhaka time, compared to the minute with seconds ignored, is refused with 422 naming `scheduled_at`. A time later than the current Dhaka minute is accepted.
- **FR2.3** A follow-up is refused with 409 when the lead's owner already has a Planned follow-up with the same Dhaka date and start minute. The check uses the lead owner's schedule, whichever user makes the request. It applies to Calls and Meetings alike. Of two concurrent requests for the same slot, at most one succeeds. The 409 response names the existing follow-up. A manager sees its ID, scheduled time and owner (R-09). A salesperson sees only the ID and time of their own follow-up.

### 3.3 Follow-up lifecycle (FR3)

- **FR3.1** The owner marks a Planned follow-up Done with a non-empty outcome. Only a Planned follow-up can be marked Done.
- **FR3.2** The owner cancels a Planned follow-up with a non-empty reason. Only a Planned follow-up can be cancelled.
- **FR3.3** A Done or Cancelled follow-up is locked: its status, date, time, outcome and reason cannot change. A request to change it returns 409. Corrections are not supported.
- **FR3.4** The owner reschedules a Planned follow-up to a new Dhaka date and start time. The new time must pass FR2.2 and FR2.3, and the follow-up is excluded from its own clash check. An Overdue follow-up may only be rescheduled to a future time (R-10). The old and new values are kept in history (FR8.1).

### 3.4 Views (FR4)

- **FR4.1** Overdue: the salesperson's Planned follow-ups whose Dhaka date is before today's Dhaka date.
- **FR4.2** Today: the salesperson's Planned follow-ups whose Dhaka date is today's Dhaka date, at any hour, including 23:30.
- **FR4.3** Upcoming: the salesperson's Planned follow-ups whose Dhaka date is after today's Dhaka date.

### 3.5 Access and reassignment (FR5)

- **FR5.1** A salesperson sees only their own leads and follow-ups. Another salesperson's lead or follow-up returns 404.
- **FR5.2** A manager sees all leads and follow-ups.
- **FR5.3** A manager reassigns a lead to another salesperson (not a manager). Only the lead's Planned follow-ups move with it. Reassigning a lead to its current owner returns 422 naming `assignee`. A lead with no Planned follow-ups can be reassigned, and the change is recorded in history.
- **FR5.4** Reassignment is atomic. If any moving Planned follow-up clashes (FR2.3) with a Planned follow-up of the receiving salesperson, the whole reassignment is refused with 409 and nothing changes. The 409 response names every clashing follow-up. A manager sees each clashing follow-up's ID, scheduled time and owner (R-09). The check and the change run in one transaction (NFR1).
- **FR5.5** Done and Cancelled follow-ups keep their original salesperson and are never moved.

### 3.6 Time (FR6)

- **FR6.1** Dates and times are shown in Dhaka time (UTC+6).
- **FR6.2** "Today", "before today", "upcoming" and the weekly window are judged on Dhaka calendar days, starting at 00:00 Dhaka time.

### 3.7 Manager numbers (FR7)

- **FR7.1** For each salesperson, the manager sees two counts: the number of Overdue follow-ups (FR4.1), and the number of follow-ups marked Done within the weekly window (FR7.2).
- **FR7.2** The weekly window runs from Sunday 00:00:00 to the following Sunday 00:00:00 (exclusive), Dhaka time, and contains the current Dhaka date. Every day counts, including Friday and Saturday. A Done follow-up is counted by its completion timestamp, not by its scheduled date. Example: for Wednesday 16 December 2026, the window runs from Sunday 13 December 2026 00:00 to Sunday 20 December 2026 00:00 (exclusive).

### 3.8 Lead history (FR8)

- **FR8.1** Each lead shows its history in order. Event types: lead created; follow-up planned; follow-up rescheduled (old and new Dhaka date and time); follow-up Done (outcome text); follow-up Cancelled (reason text); lead reassigned (from owner, to owner). Each entry shows the acting user and the time of the event.
- **FR8.2** History entries are append-only. They cannot be edited or deleted through the application or the database.

### 3.9 Implementation rules for FR2, FR3.4, FR5.4 and NFR1 (no new requirement IDs)

These rules make the checks above hold under concurrency. They are part of the contract, and tests cover them under the requirement they serve.

**Minute normalization before any conflict check.**
- A requested start time is normalized to the whole minute before any check: seconds and fractions of a second are set to zero (truncated), in Dhaka time, and the result is stored in UTC.
- FR2.2 (past check) and FR2.3 (clash check) run on the normalized value only. A request for 10:30:45 Dhaka is treated as 10:30 Dhaka.
- The stored value is always a whole minute (see the ERD CHECK on `scheduled_at`).
- Test: 10:30:45 and 10:30:00 for the same owner and date produce a 409 on the second request.

**Consistent lock ordering.** Every transaction that writes follow-ups follows one order, for scheduling (FR2), rescheduling (FR3.4) and lead reassignment (FR5.4):
1. Lock the lead row (`lead` by id). For reassignment this is the lead being moved.
2. Lock the Planned follow-up rows that take part in the check, in ascending follow-up id order (`FOR UPDATE`). For scheduling and rescheduling these are the owner's Planned follow-ups for the same Dhaka date. For reassignment these are the moving follow-ups and the receiving owner's Planned follow-ups for the same dates.
3. Perform the check, then the insert or update.

No transaction locks a follow-up row before its lead row, and no transaction locks rows out of id order. Together these prevent deadlocks between the three operations. The unique index (FR2.3, NFR1) remains the final guarantee if a check is missed.

Test: two concurrent reassignments that move follow-ups between the same two owners, and a concurrent reschedule into the same slot, complete without deadlock; exactly one request of each conflicting pair succeeds, and the others return 409.

## 4. Non-Functional Requirements

- **NFR1 Concurrency**: the clash check (FR2.3) and the reassignment check (FR5.4) run in one transaction, backed by a database constraint so that two concurrent requests for the same owner, date and minute cannot both succeed. Test: two simultaneous requests for the same slot produce one 201 and one 409.
- **NFR2 Access control**: every route checks the user's role and ownership on the server. Passwords are stored hashed. Missing or invalid credentials return 401; a role that is not allowed returns 403; another user's record returns 404. Test: each rule in FR1 to FR5 has one request that returns the stated code.
- **NFR3 Input and errors**: every input is checked on the server. Invalid input returns 422 naming the bad fields. A clash, a locked follow-up or a conflicting transfer returns 409. No stack trace reaches the user. Test: each endpoint has one request with bad input that returns 422, 409 or 404 as stated.
- **NFR4 Time storage**: times are stored in UTC and converted to Dhaka time for display and for the day rules in FR6. Test: a stored value of 2026-12-18 17:30 UTC displays as 2026-12-18 23:30 Dhaka.
- **NFR5 Local run**: on a fresh clone, `docker compose up` builds and starts every service. The schema is created by migrations, and seed data is loaded at first start. Root `Makefile` targets `install`, `test`, `lint` and `audit` work on a fresh clone, with no hand-started database and no hand-made `.env`. Test: a fresh clone runs the four targets and the stack starts with one command.
  Clarification: `make install` and `make test` need no manual database and no manual environment setup. `make test` starts the database service from Compose itself, waits for its health check, creates the test database, and copies `.env.example` to `.env` when `.env` is missing. Prerequisites are limited to Docker, Python 3.13 and Node.js; nothing else is installed by hand.
- **NFR6 Coverage**: the test command reports line coverage per part. The API is at least 80%; the web screen is at least 65%. Test: the coverage report shows both figures.
- **NFR7 Lists**: lists that can grow are paged: 50 items per page by default, a `page` parameter, sorted by scheduled time with the ID as a stable tie-break. Test: with 120 items, page 1 returns 50, page 3 returns 20, and the order is the same on every request.
- **NFR8 Names and text**: names, letters and searches accept Bangla text as well as English, from saving to display, unchanged. Test: a lead named with Bangla letters is saved, listed and found by a search on those letters.
- **NFR9 Screen**: labels are plain and the screen has no decorative text. Each main flow (plan a follow-up, mark Done, view Today) works with the keyboard alone and is readable at 375 px wide. Test: an end-to-end run completes each flow with keyboard input only at 375 px.
- **NFR10 Logs**: logs never hold passwords, tokens or personal data. Test: a log scan after the test run finds no test password or token string.
- **NFR11 Secrets**: no secret is committed. `.env.example` lists every setting with fake values. Test: a repository scan finds no `.env` file and no secret value.

## 5. Data Requirements

- The data model is in `erd.md`. Entities: user, lead, follow-up, lead event (history).
- Times are stored as UTC timestamps. Follow-up start times are whole minutes (seconds are zero).
- Completion timestamps are stored for Done follow-ups (FR7.2).
- Lead history is append-only (FR8.2).
- Text fields accept Unicode (NFR8). The database encoding is UTF-8.

## 6. Interfaces

### 6.1 REST API (summary; the full contract is generated as OpenAPI by drf-spectacular)

| Method and path | Who | Purpose | Requirements |
|---|---|---|---|
| POST /api/auth/login | Anyone | Start a session | NFR2 |
| POST /api/auth/logout | Signed-in user | End the session | NFR2 |
| GET /api/leads | Manager: all; salesperson: own | List leads, paged | FR5.1, FR5.2, NFR7 |
| POST /api/leads | Manager | Create and assign a lead | FR1.1, FR1.2 |
| GET /api/leads/{lead_id} | Owner or manager | Lead detail | FR5.1, FR5.2 |
| POST /api/leads/{lead_id}/reassign | Manager | Reassign with atomic check | FR5.3, FR5.4 |
| GET /api/leads/{lead_id}/history | Owner or manager | Lead history | FR8.1 |
| GET /api/leads/{lead_id}/follow-ups | Owner or manager | Follow-ups of a lead | FR5.1, FR5.2 |
| POST /api/leads/{lead_id}/follow-ups | Owner (salesperson) | Plan a follow-up | FR2.1, FR2.2, FR2.3 |
| POST /api/follow-ups/{follow_up_id}/done | Owner | Mark Done | FR3.1, FR3.3 |
| POST /api/follow-ups/{follow_up_id}/cancel | Owner | Cancel | FR3.2, FR3.3 |
| POST /api/follow-ups/{follow_up_id}/reschedule | Owner | Reschedule | FR3.4, FR3.3 |
| GET /api/worklist?view=overdue\|today\|upcoming | Salesperson (own) | Worklist views | FR4.1 to FR4.3 |
| GET /api/team/summary?week=current | Manager | Per-salesperson counts | FR7.1, FR7.2 |
| GET /api/salespeople | Manager | Owner choice for assignment | FR1.1 |

Each response is JSON. Errors return a body that names the bad field (422), the conflicting record (409) or the reason (401, 403, 404).

### 6.2 Screen

- Login page; lead list (manager: all leads; salesperson: own); lead page with follow-ups, plan form, actions (Done, cancel, reschedule), reassignment (manager) and history; worklist page with Overdue, Today and Upcoming; team page with per-salesperson counts (manager).
- Built with Django Templates and Alpine.js under its CSP build. Keyboard use and 375 px layout (NFR9).

### 6.3 External interfaces

None. No email, SMS or payment interface (out of scope).

## 7. Verification

Each FR and NFR has at least one test named after it (team practice). The minimum set:

| Requirement | Test kind | Test case (name) |
|---|---|---|
| FR1.1, FR1.2 | API | creates lead as manager; salesperson create returns 403 |
| FR2.1 | API | owner plans follow-up; manager gets 403; other salesperson gets 404 |
| FR2.2 | API and unit | past time returns 422 on scheduled_at; time one minute later accepted |
| FR2.3, NFR1 | DB integration and API | clash returns 409 naming follow-up; two concurrent requests give one 201 and one 409 |
| FR3.1 to FR3.3 | API | Done with outcome; empty outcome refused; change after Done returns 409 |
| FR3.4 | API | reschedule of Overdue to past time refused; to future time accepted |
| FR4.1 to FR4.3 | unit and API | 23:30 Today stays under Today; day before is Overdue |
| FR5.1, FR5.2 | API | other salesperson's lead returns 404; manager sees all |
| FR5.3 | API | reassign to same owner returns 422 naming assignee |
| FR5.4 | DB integration | one clashing follow-up refuses the whole reassignment with no partial change |
| FR5.5 | API | Done follow-up keeps original owner after reassignment |
| FR6.1, FR6.2, NFR4 | unit | 17:30 UTC shows as 23:30 Dhaka; day boundary at 00:00 Dhaka |
| FR7.1, FR7.2 | unit and API | window for 16 Dec 2026 is 13 Dec to 20 Dec; Friday Done counted |
| FR8.1, FR8.2 | API and DB | each event type appears; update or delete of history is refused |
| FR2.2, FR2.3, FR3.4, FR5.4 (3.9) | unit and DB integration | 10:30:45 and 10:30:00 clash after normalization; concurrent operations do not deadlock |
| NFR2 | API | missing credentials 401; wrong role 403; other user's record 404 |
| NFR3 | API | each endpoint has one bad-input request |
| NFR5 | run | fresh clone: make install, make test, make lint, make audit, docker compose up |
| NFR6 | run | coverage report shows API at least 80% and web at least 65% |
| NFR7 | API | 120 items: page 1 has 50, page 3 has 20, order stable |
| NFR8 | API | Bangla name saved, listed and found |
| NFR9 | UI (Playwright) | keyboard-only plan, Done and Today at 375 px |
| NFR10 | run | log scan finds no test password or token |
| NFR11 | run | repository scan finds no secret |

Test folders: `tests/unit`, `tests/api`, `tests/db` (or inside the Django test package), `e2e/` for browser tests. Each test folder and its configuration are committed.

## 8. Traceability

Requirement IDs are the same as in `requirements.md` (42 IDs). The paper items map as in the PRD section 9.

## 9. Open Items

- OQ2: the detailed spec on another machine. It is reviewed once it can be read.
- OQ3: accessibility level (WCAG). Not set in the approved requirements; no level is assumed here.
- Exact dependency versions: pinned by the Architect in the lock files at project setup. This SRS names tools, not version numbers.
