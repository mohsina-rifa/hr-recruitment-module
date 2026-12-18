# CRM Project 2, Sales Follow-ups: Product Requirements Document (PRD)

BMAD agent: Product Manager (John)
Status: version 1.1, approved by the user (2026-12-18), with the technology stack decision recorded in section 7. The SRS follows in the next step.
Source of truth for requirement IDs: `requirements.md`. Every FR, NFR and constraint ID below is used as written there.

## Change Log

| Date | Version | Description | Author |
|---|---|---|---|
| 2026-12-18 | 1.0 | First full draft from the approved requirements and BRD (R-09 and R-10 included). PM checklist run once; substantive findings resolved. | Product Manager (John) |
| 2026-12-18 | 1.1 | PRD approved by the user. Technology stack decision recorded in section 7 (OQ1 closed). Architect to finalize dependency versions and technical design. | Product Manager (John) |

## 1. Goals and Background Context

### Goals

- Salespeople record, reschedule, complete or cancel planned calls and meetings per lead, with a history for each lead (FR2, FR3, FR8).
- Managers create, assign and reassign leads; a reassignment moves the lead's Planned follow-ups or is refused in full (FR1, FR5).
- Salespeople see Overdue, Today and Upcoming follow-ups on Dhaka calendar days, in Dhaka time (FR4, FR6).
- One salesperson cannot hold two Planned follow-ups at the same Dhaka date and start minute, even under concurrent requests (FR2.3, NFR1).
- Managers see each salesperson's Overdue count and Done-this-week count over a seven-day Sunday-to-Sunday window (FR7).

### Background

Acme Tees salespeople promise customers a call and then forget it. Three customers waited last month and bought elsewhere. The sales team needs one place that shows whom to call and when, shows missed work, and lets a manager move a lead without losing its planned calls.

The assignment (paper "Project 2, Sales Follow-ups") sets eight requirements, one project with an API, a database and a simple screen. This PRD covers only those eight requirements. Automatic assignment, teams, SMS, email and quotations are out of scope.

## 2. Problem Statement and Users

| Who | Problem | Need |
|---|---|---|
| Salesperson | Forgets planned calls and meetings on own leads | A daily worklist (Overdue, Today, Upcoming) and a way to record outcomes |
| Sales manager | Cannot see gaps, cannot move a lead without losing its calls, and has no team numbers | Reassignment that keeps planned work, per-salesperson counts, lead history |
| Trainer or assessor | Checks the project | Runs it locally from a fresh clone with one command |

Measures of success are taken from the BRD goals G1 to G4: no forgotten follow-up, manager view of who is behind, lossless reassignment, and a traceable history for every lead.

## 3. Roles and Permissions

- **Salesperson**: plans, marks Done, cancels and reschedules follow-ups on own leads only. Sees only own leads and follow-ups. Cannot create leads (FR1.2, FR2.1, FR5.1).
- **Manager**: creates, assigns and reassigns leads. Views all leads and follow-ups and the team numbers. Does not plan, complete, cancel or reschedule follow-ups (FR1.1, FR5.2, FR5.3, FR7.1).

Each user has one role, Manager or Salesperson (A1).

## 4. MVP Scope

### 4.1 Must have (all required by the assignment)

| Area | Requirements |
|---|---|
| Leads | FR1.1, FR1.2 |
| Planning | FR2.1, FR2.2, FR2.3 |
| Lifecycle | FR3.1, FR3.2, FR3.3, FR3.4 |
| Views | FR4.1, FR4.2, FR4.3 |
| Access and reassignment | FR5.1 to FR5.5 |
| Time | FR6.1, FR6.2 |
| Manager numbers | FR7.1, FR7.2 |
| History | FR8.1, FR8.2 |
| Quality and run | NFR1 to NFR11 |

### 4.2 Out of scope

- Automatic assignment of leads.
- Teams.
- SMS and email notifications.
- Quotations.
- Lead notes, and corrections to Done or Cancelled follow-ups (removed at revision 2; the paper does not require them).
- Hosted deployment and CI pipelines (C2).
- Weekend planning restrictions (A6; the assignment does not mandate one).

### 4.3 Rationale for scope decisions

Every must-have row traces to a paper item (see section 9). Lead notes and corrections were removed because the assignment does not ask for them and no requirement supports them. Hosted deployment and CI are excluded by the team's local-only practice.

### 4.4 MVP validation approach

- Validation is the acceptance tests for each requirement (section 6) and the coverage and run checks in NFR5 and NFR6. The assignment has no user pilot.
- Learning goals are limited to whether the views and reassignment rules work as the paper describes.
- Moving beyond the MVP is not planned in this intent. Any later change goes through the correct-course task.

## 5. User Experience Requirements

### 5.1 Overall experience and platform

- Platform: web, responsive, with a simple screen (C1). Target device width is 375 px and wider (NFR9).
- Labels are plain, and the screen has no decorative text (NFR9).
- Bangla and English text are accepted and displayed unchanged (NFR8).

### 5.2 Core flows

| Flow | Entry | Result |
|---|---|---|
| Plan a follow-up | Lead page, salesperson | Planned follow-up shown on the lead and in Upcoming or Today |
| Mark Done or cancel | Follow-up, owner | Outcome or reason recorded, follow-up locked |
| Reschedule | Follow-up, owner | New date and time; old values kept in history |
| View Overdue, Today, Upcoming | Worklist, salesperson | Lists sorted by scheduled time, paged (NFR7) |
| View team numbers | Team page, manager | Overdue and Done-this-week counts per salesperson (FR7.1) |
| Create and reassign a lead | Lead page, manager | Lead created or owner changed; Planned follow-ups move, or the change is refused in full (FR5.4) |
| View lead history | Lead page, any permitted user | Ordered history entries (FR8.1) |

### 5.3 Usability and error handling

- Each main flow (plan, mark Done, view Today) works with the keyboard alone (NFR9).
- Errors name the bad field (422, `scheduled_at` or `assignee`) or the conflicting follow-up (409, FR2.3 and FR5.4). No stack trace reaches the user (NFR3).
- A manager sees the conflicting follow-up's ID, time and owner in a clash refusal. A salesperson sees only the ID and time of their own follow-up (R-09).

### 5.4 Accessibility

- The only accessibility requirements are NFR8 and NFR9. A WCAG level is not set in the approved requirements, so none is claimed here. It is recorded as open question OQ3.

## 6. Requirements

The IDs and wording below follow `requirements.md`. Each has a pass or fail test in that document or in section 6.3.

### 6.1 Functional requirements

- **FR1.1** A manager creates a lead and assigns it to exactly one salesperson. A lead has one owner at any time.
- **FR1.2** A salesperson cannot create a lead. The request returns 403.
- **FR2.1** The lead's owner plans a follow-up with a type (Call or Meeting), a date, a start time and a non-empty note. A new follow-up starts as Planned. A manager's request returns 403. Another salesperson's request returns 404.
- **FR2.2** Past times are refused. A follow-up is refused when its scheduled Dhaka date and start time are equal to or earlier than the current Dhaka time at the minute the request is processed. Seconds are ignored. Refusal returns 422 naming `scheduled_at`.
- **FR2.3** A follow-up is refused when the lead's owner already has a Planned follow-up with the same Dhaka date and start minute, whichever user makes the request. It applies to Calls and Meetings alike. Concurrent requests: at most one succeeds. Refusal returns 409 and names the existing follow-up (R-09 applies).
- **FR3.1** The owner marks a Planned follow-up Done with a non-empty outcome.
- **FR3.2** The owner cancels a Planned follow-up with a non-empty reason.
- **FR3.3** A Done or Cancelled follow-up is locked. A request to change it returns 409. Corrections are not supported.
- **FR3.4** The owner reschedules a Planned follow-up to a new Dhaka date and start time. An Overdue follow-up may only be rescheduled to a future time (R-10). FR2.2 and FR2.3 apply to the new time, and the follow-up is excluded from its own clash check. History keeps old and new values.
- **FR4.1** Overdue: the salesperson's Planned follow-ups whose Dhaka date is before today's Dhaka date.
- **FR4.2** Today: Planned follow-ups whose Dhaka date is today's, at any hour.
- **FR4.3** Upcoming: Planned follow-ups whose Dhaka date is after today's.
- **FR5.1** A salesperson sees only their own leads and follow-ups. Another salesperson's record returns 404.
- **FR5.2** A manager sees all leads and follow-ups.
- **FR5.3** A manager reassigns a lead to another salesperson (not a manager). Only Planned follow-ups move. Reassigning to the current owner returns 422 naming `assignee`. A lead with no Planned follow-ups can still be reassigned, and the change is recorded in history.
- **FR5.4** Reassignment is atomic. If any moving Planned follow-up clashes with the receiving salesperson's Planned follow-up (FR2.3), the whole change is refused with 409, with no partial change. The refusal names every clash. The check and the change run in one transaction (NFR1). A manager sees each clashing follow-up's ID, time and owner (R-09).
- **FR5.5** Done and Cancelled follow-ups keep their original salesperson and are never moved.
- **FR6.1** Dates and times are shown in Dhaka time (UTC+6).
- **FR6.2** "Today", "before today", "upcoming" and the weekly window are judged on Dhaka calendar days, starting at 00:00 Dhaka time.
- **FR7.1** For each salesperson, the manager sees the Overdue count (FR4.1) and the count of follow-ups marked Done in the weekly window (FR7.2).
- **FR7.2** The weekly window runs from Sunday 00:00:00 to the following Sunday 00:00:00 (exclusive), Dhaka time, and contains the current Dhaka date. Every day counts. A Done follow-up is counted by its completion timestamp. Example: the window for Wednesday 16 December 2026 runs from Sunday 13 December 2026 00:00 to Sunday 20 December 2026 00:00 (exclusive).
- **FR8.1** Each lead shows its history in order: lead creation, follow-up planned, follow-up rescheduled (old and new Dhaka date and time), follow-up Done (with outcome), follow-up Cancelled (with reason), lead reassignment (from, to). Each entry shows the acting user and the time.
- **FR8.2** History entries are append-only. They cannot be edited or deleted through the application.

### 6.2 Non-functional requirements

- **NFR1 Concurrency**: the clash check (FR2.3) and reassignment check (FR5.4) run in one transaction, backed by a database constraint. Test: two simultaneous requests for the same slot produce one 201 and one 409.
- **NFR2 Access control**: every route checks role and ownership on the server. Passwords are stored hashed. Missing or invalid credentials return 401; a role not allowed returns 403; another user's record returns 404.
- **NFR3 Input and errors**: every input is checked on the server. Invalid input returns 422 with bad field names. Clash, locked and conflicting transfer return 409. No crash or stack trace reaches the user.
- **NFR4 Time storage**: stored in UTC, shown in Dhaka time. Test: 2026-12-18 17:30 UTC displays as 2026-12-18 23:30 Dhaka.
- **NFR5 Local run**: on a fresh clone, `docker compose up` builds and starts every service. Schema by migrations; seed data loaded at first start. Root `Makefile` targets `install`, `test`, `lint` and `audit` work on a fresh clone.
- **NFR6 Coverage**: line coverage is reported per part. API at least 80%; web screen at least 65%.
- **NFR7 Lists**: lists are paged, 50 items per page by default, with a `page` parameter, sorted by scheduled time. Test: with 120 items, page 1 returns 50, page 3 returns 20, and the order is stable.
- **NFR8 Names and text**: Bangla and English text are accepted, stored, listed and searched unchanged.
- **NFR9 Screen**: plain labels; each main flow works with the keyboard alone and is readable at 375 px wide.
- **NFR10 Logs**: no passwords, tokens or personal data in logs.
- **NFR11 Secrets**: no secret committed; `.env.example` lists every setting with fake values.

### 6.3 Test traceability

Every FR and NFR has at least one test named after it in the test plan. The PM does not define test cases here; the QA checkpoints and the stories stage carry them.

## 7. Technical Assumptions and Constraints

### 7.1 Approved technology stack (decided by the user, 2026-12-18)

One application at the repository root, in Python (permitted by the course stack list: python, django).

| Layer | Choice |
|---|---|
| Back end framework | Django 5.2 LTS |
| API | Django REST Framework (DRF), with drf-spectacular for the OpenAPI file |
| Screen | Django Templates, with Alpine.js under its CSP build |
| Database | PostgreSQL 17 |
| Language runtime | Python 3.13 |
| Back end tests | pytest |
| Screen tests | Vitest (unit), Playwright (browser; own folder, starts the app it tests) |
| Lint and format | Ruff (Python), djLint (templates), ESLint (JavaScript) |
| Static files and serving | Gunicorn, WhiteNoise |
| Local run | Docker Compose |

The Architect finalizes dependency versions (pinned in the lock file) and the technical design. No HR-specific application code or business logic is copied from `week-1-hr/` or any other project. The stack is a choice of tools only; all behaviour comes from the requirements in section 6.

### 7.2 Other constraints for the Architect

- **C2** Local execution only. No hosted deployment, no CI pipeline in this intent.
- **C3** The user makes every commit by hand. AI-DLC makes no commits and no pushes.
- **C5** The detailed spec linked in the paper is on another machine and cannot be read. This PRD relies on the paper's eight requirements only (OQ2).
- Repository structure (one application at the root or several in folders) is left to the Architect.
- Test approach is fixed by the team practices: test-after, with each layer tested before it counts as done, unit tests away from the database and network, API tests with one good and one bad input per endpoint, and UI tests in a real browser in their own folder. The team sets the coverage floors (NFR6).
- Times are stored in UTC and converted to Dhaka time for display and day rules (NFR4).

## 8. Epic List

Epic goals only. The epic and story breakdown, with Given / When / Then acceptance criteria, is written at the User Stories stage, after this PRD is approved.

1. **Foundation and access**: project setup, local run (NFR5), login with Manager and Salesperson roles and access checks (A1, NFR2), seed data.
2. **Leads and assignment**: lead creation and assignment by a manager, and atomic reassignment of Planned follow-ups (FR1, FR5).
3. **Follow-up planning and lifecycle**: planning with past and clash checks, Done, cancel and reschedule with locking (FR2, FR3).
4. **Worklist and time**: Overdue, Today and Upcoming views in Dhaka time (FR4, FR6).
5. **Manager numbers and lead history**: per-salesperson counts for the weekly window and the lead history (FR7, FR8).

Sequence: 1, then 2 and 3 (3 depends on 2 for the owner rules), then 4, then 5. Epic 4 depends on planning from 3. Epic 5 depends on lifecycle events from 3 and 2.

## 9. Traceability to the Assignment

| Paper item | Requirements | Epic |
|---|---|---|
| 01 Record | FR1.1, FR2.1 | 2, 3 |
| 02 Check | FR2.2, FR2.3, FR3.4, FR5.4, NFR1 | 3, 2 |
| 03 Flow | FR3.1, FR3.2, FR3.3 | 3 |
| 04 Find | FR4.1, FR4.2, FR4.3 | 4 |
| 05 Access | FR1.2, FR5.1, FR5.2, FR5.3, FR5.4, FR5.5 | 2, 1 |
| 06 Time | FR2.2, FR3.4, FR6.1, FR6.2, NFR4 | 4 |
| 07 Numbers | FR7.1, FR7.2 | 5 |
| 08 History | FR8.1, FR8.2 | 5 |

## 10. Dependencies and Risks

| Risk | Effect | Response |
|---|---|---|
| Two requests book the same slot together | Double booking | One transaction and a database constraint (NFR1) |
| Clash check uses the wrong schedule | A double booking slips through | Always check the lead owner's schedule (FR2.3) |
| Reassignment partly applied | Lost or split follow-ups | Atomic change in one transaction (FR5.4) |
| Detailed spec differs from the paper | Rework | Review once the spec can be read (OQ2) |
| Dependency versions not pinned | Drift between machines | Architect pins versions in the lock file before code generation (section 7.1) |

## 11. Open Questions

- **OQ1** Closed: the stack is decided (section 7.1). Dependency versions and technical design are left to the Architect.
- **OQ2** The detailed spec on another machine: reviewed once it can be read.
- **OQ3** Accessibility level (WCAG): not set in the approved requirements. Decide at the Architect or stories stage if the team wants one; no level is assumed here.

## 12. PM Checklist Result

The PM checklist was run once against this PRD. Items that do not apply to a course assignment (market research, competitive analysis, user research, KPIs with baselines and timelines, release frequency, stakeholder approval process) are marked not applicable, not failed. Substantive findings were resolved in this draft: lead notes and corrections were removed from scope, the Overdue reschedule rule (R-10) and the manager view of clashes (R-09) were carried into the requirements, and the epic sequence was written down.

| Category | Status | Critical issues |
|---|---|---|
| 1. Problem Definition and Context | PARTIAL | No user research or market data exists for the assignment; the problem and users are stated from the BRD. |
| 2. MVP Scope Definition | PASS | Must-haves trace to the paper; out-of-scope list is explicit. |
| 3. User Experience Requirements | PARTIAL | Accessibility level not set (OQ3); screen layout is a conceptual outline, not a design. |
| 4. Functional Requirements | PASS | Each FR has a pass or fail statement; wording is consistent with `requirements.md`. |
| 5. Non-Functional Requirements | PASS | NFR1 to NFR11 each have a test. Performance targets beyond concurrency and paging are not required by the paper. |
| 6. Epic and Story Structure | PARTIAL | Epic goals are set; stories and Given / When / Then criteria come at the User Stories stage. |
| 7. Technical Guidance | PARTIAL | Constraints handed to the Architect; the stack is open by decision (C4). |
| 8. Cross-Functional Requirements | PASS | Data entities are the lead, follow-up and history records; storage is decided by the Architect. |
| 9. Clarity and Communication | PASS | Terms are defined in the requirements; this PRD is versioned in the change log. |

Rough estimate: about 70% of applicable items are complete. Status: PARTIAL overall for the assignment scope.

**Most critical gaps.** None blocks the Architect. The stack (OQ1) and the spec on another machine (OQ2) are known, and both are decided by design, not by the PM.

**Final decision**: READY FOR ARCHITECT. OQ1 is closed by the stack decision in section 7.1; OQ2 and OQ3 are carried forward. Epic and story breakdown, SRS and QA checkpoints follow after approval, in BMAD order.
