# CRM Project 2, Sales Follow-ups: Epics

BMAD agent: Product Manager (John)
Status: version 1.1, all five epics approved by the user (2026-12-19). FR5.4 and FR5.5 completion and verification are tracked in Epic 3 (section 3.2). Follows the BMAD greenfield method. No brownfield task was used. Built from the approved PRD (version 1.1, section 8 epic list), SRS (version 1.1) and personas (version 1.0). The epic count (5) and every requirement ID are preserved as approved. User stories with Given / When / Then acceptance criteria follow after approval.

## Change Log

| Date | Version | Description | Author |
|---|---|---|---|
| 2026-12-19 | 1.1 | Approved. FR5.4 and FR5.5 (follow-up part of reassignment) moved to Epic 3 for implementation, completion and verification; Epic 2 no longer depends on Epic 3. No requirement ID changed. | Product Manager (John) |
| 2026-12-19 | 1.0 | First full draft of the five approved epics: objectives, scope, requirement mappings, dependencies and completion criteria. Coverage of every FR and NFR verified (section 5). | Product Manager (John) |

## 1. Epic Summary

| Epic | Name | Primary requirements | Depends on |
|---|---|---|---|
| 1 | Foundation and access | FR5.1, FR5.2, NFR2, NFR3, NFR5, NFR6, NFR8, NFR9, NFR10, NFR11 (A1) | None |
| 2 | Leads and assignment | FR1.1, FR1.2, FR5.3 (lead path) | Epic 1 |
| 3 | Follow-up planning and lifecycle | FR2.1, FR2.2, FR2.3, FR3.1, FR3.2, FR3.3, FR3.4, FR5.4, FR5.5 (follow-up move), NFR1 | Epic 1, Epic 2 (lead owner and reassignment path) |
| 4 | Worklist and time | FR4.1, FR4.2, FR4.3, FR6.1, FR6.2, NFR4, NFR7 | Epic 3 (planned follow-ups) |
| 5 | Manager numbers and lead history | FR7.1, FR7.2, FR8.1, FR8.2 | Epic 2 and Epic 3 (events) |

Sequence: 1, then 2, then 3, then 4, then 5. The follow-up part of reassignment (FR5.4, FR5.5) is implemented and verified in Epic 3; see section 3.2.

## 2. Epics

### Epic 1: Foundation and access

**Objective**

A fresh clone runs the whole system locally with one command, and every route checks who the user is and what role they have.

**Scope**

- Project skeleton: one Django application at the repository root, PostgreSQL 17 database, Docker Compose (API, database, web), root Makefile targets `install`, `test`, `lint` and `audit` that need no manual database or environment setup (NFR5, SRS 3.9 and NFR5 clarification).
- Login with email and password; two roles, Manager and Salesperson; one role per user (A1, NFR2).
- Server-side role and ownership checks on every route: 401 when credentials are missing or invalid, 403 when the role is not allowed, 404 for another user's record (NFR2, FR5.1, FR5.2).
- Passwords stored hashed; no secret in code; `.env.example` lists every setting with fake values (NFR11, NFR10).
- Input and error handling framework: 422 naming bad fields, 409 for conflicts, no stack trace shown (NFR3).
- Bangla and English text accepted and stored unchanged (NFR8).
- Base screen layout: plain labels, keyboard use, readable at 375 px (NFR9).
- Test setup per part, with coverage reports (API at least 80%, web at least 65%) (NFR6).
- Seed data loaded on first start so the app can be tried at once (NFR5).
- Dependency versions pinned compatibly in the lock files during this epic (SRS 2.3).

**Requirement mappings**

| Requirement | Mapping |
|---|---|
| FR5.1 | Salesperson sees only own leads and follow-ups; other records return 404 |
| FR5.2 | Manager sees all leads and follow-ups |
| NFR2 | Role and ownership checks; hashed passwords |
| NFR3 | Input and error framework |
| NFR5 | Compose, Makefile, seed data |
| NFR6 | Coverage reports per part |
| NFR8 | UTF-8 text storage and display |
| NFR9 | Base layout and keyboard use |
| NFR10 | Logs without passwords, tokens or personal data |
| NFR11 | No committed secret; `.env.example` |
| A1 | One role per user |

**Dependencies**

None. Every other epic builds on this one.

**Completion criteria**

- On a fresh clone, `docker compose up` builds and starts all services, and `make install`, `make test`, `make lint` and `make audit` run with no manual setup (NFR5).
- Login works for both roles; a missing or wrong password returns 401 (NFR2).
- A Salesperson request for another user's record returns 404; a manager's request on a salesperson-only action returns 403 (NFR2, FR5.1, FR5.2).
- Every route's tests include one good and one bad input (team practice).
- Coverage report shows API at least 80% and web at least 65% (NFR6).
- Lint reports no errors; no rule is switched off (team practice).

### Epic 2: Leads and assignment

**Objective**

A manager can create leads, assign each to one salesperson, and reassign a lead; a reassignment never leaves a lead's Planned follow-ups behind or half-moved.

**Scope**

- Manager creates a lead and assigns exactly one owner (FR1.1, A2).
- Salesperson cannot create a lead; the request returns 403 with no lead created (FR1.2).
- Manager reassigns a lead to another salesperson, not to a manager (FR5.3). Reassigning to the current owner returns 422 naming `assignee`.
- A lead with no Planned follow-ups can be reassigned, and the change is recorded in history (FR5.3).
- Lead-only reassignment path: the lead owner changes in one transaction with the lead row locked first (FR5.3, SRS 3.9). When a lead has no follow-ups, this is the whole change.
- The follow-up part of reassignment (FR5.4 atomic move and FR5.5) is out of this epic's scope and is delivered in Epic 3 (section 3.2).
- Lead list: manager sees all leads, salesperson sees own leads (FR5.1, FR5.2 via Epic 1).

**Requirement mappings**

| Requirement | Mapping |
|---|---|
| FR1.1 | Manager creates and assigns one owner |
| FR1.2 | Salesperson create returns 403 |
| FR5.3 | Manager reassigns to a salesperson; 422 for same owner (lead path, this epic) |
| A2 | Exactly one owner; owner changes recorded |

**Dependencies**

Epic 1 (roles, checks, framework). This epic does not depend on Epic 3.

**Completion criteria**

- A manager creates a lead and assigns it; a salesperson's create returns 403 and no lead is created (FR1.1, FR1.2).
- Reassigning to the current owner returns 422 naming `assignee`.
- A reassignment of a lead with no follow-ups succeeds and writes a history entry (FR5.3).
- Lead owner changes are atomic in one transaction with the lead row locked (FR5.3, SRS 3.9).
- The FR5.4 and FR5.5 completion criteria are not checked in this epic; they are checked in Epic 3, criteria CR-3.9 and CR-3.10.
- Tests named after each acceptance criterion and each edge case (team practice).

### Epic 3: Follow-up planning and lifecycle

**Objective**

Salespeople plan, complete, cancel and reschedule calls and meetings on their own leads, with past times, clashes and locked records always refused.

**Scope**

- Owner plans a Call or Meeting with type, Dhaka date, start time and non-empty note; a new follow-up is Planned (FR2.1, A3).
- Past times are refused: a follow-up is refused when its Dhaka date and start time are equal to or earlier than the current Dhaka time at the minute processed; seconds ignored; 422 naming `scheduled_at` (FR2.2, A4, A5).
- Clash rule: the lead owner cannot have two Planned follow-ups at the same Dhaka date and start minute, whichever user makes the request; applies to Calls and Meetings; enforced by a partial unique index; concurrent requests: one succeeds, the other gets 409 naming the existing follow-up (FR2.3, NFR1, BR3, R-09).
- Owner marks Planned as Done with non-empty outcome (FR3.1).
- Owner cancels Planned with non-empty reason (FR3.2).
- Done and Cancelled are locked; changes return 409; corrections are not supported (FR3.3).
- Owner reschedules a Planned follow-up to a new Dhaka date and start time; an Overdue follow-up moves only to a future time (R-10); FR2.2 and FR2.3 apply and the follow-up is excluded from its own clash check; history keeps old and new values (FR3.4).
- Follow-up part of reassignment (FR5.4): when a lead owner changes, the lead's Planned follow-ups move to the new owner in the same transaction as the owner change. The lead row is locked first, then the affected follow-up rows by ascending id, then the clash check and the write (SRS 3.9). If any moving follow-up clashes with the receiving salesperson's Planned follow-up, the whole change is refused with 409 and no partial change; the 409 names every clash with its ID, time and owner (R-09).
- Done and Cancelled follow-ups keep the original salesperson and are never moved (FR5.5).
- Lead history entries for planned, rescheduled, done and cancelled actions are written with the action (feeds Epic 5).
- Lock order for scheduling and rescheduling: lead row, then follow-up rows by ascending id, then check and write; minute normalization before checks (SRS 3.9).

**Requirement mappings**

| Requirement | Mapping |
|---|---|
| FR2.1 | Owner plans; manager 403; other salesperson 404 |
| FR2.2 | Past time refused, 422 on `scheduled_at` |
| FR2.3 | Clash refused, 409; at most one concurrent success |
| FR3.1 | Done with outcome |
| FR3.2 | Cancel with reason |
| FR3.3 | Locked terminal rows, 409 |
| FR3.4 | Reschedule with Overdue future-only rule (R-10) |
| FR5.4 | Atomic follow-up move on reassignment; 409 naming every clash (R-09) |
| FR5.5 | Done and Cancelled stay with the original owner |
| NFR1 | Transaction and unique index; concurrency test |
| A3 | Call and Meeting follow identical rules |
| A5 | Clash compares date and minute only |

**Dependencies**

Epic 1 (access and framework). Epic 2 (lead ownership rules used by the clash check).

**Completion criteria**

- A salesperson plans a follow-up on own lead: 201; a manager's request: 403; another salesperson's lead: 404 (FR2.1).
- A past time returns 422 naming `scheduled_at`; equal to the current Dhaka minute also refused (FR2.2).
- Two simultaneous requests for the same owner, Dhaka date and minute produce one 201 and one 409 (FR2.3, NFR1).
- Done without outcome and cancel without reason are refused; valid Done and cancel succeed (FR3.1, FR3.2).
- Any change to a Done or Cancelled follow-up returns 409 (FR3.3).
- An Overdue follow-up can only be rescheduled to a future time; the old and new values appear in history (FR3.4, R-10).
- CR-3.9: reassigning a lead with a Planned follow-up that clashes with the receiving salesperson's Planned follow-up returns 409 naming that follow-up's ID, time and owner, and no owner or follow-up changes (FR5.4, R-09).
- CR-3.10: reassigning a lead with several Planned follow-ups, where one clashes, returns 409 naming every clash and leaves all follow-ups with the original owner (FR5.4).
- CR-3.11: Done and Cancelled follow-ups keep the original owner after a reassignment (FR5.5).
- CR-3.12: two concurrent reassignments that clash produce one success and one 409 (FR5.4, NFR1).
- Tests named after each acceptance criterion and edge case (team practice).

### Epic 4: Worklist and time

**Objective**

Salespeople see what is overdue, due today and upcoming on Dhaka calendar days, in Dhaka time, in pages that stay in order.

**Scope**

- Overdue: own Planned follow-ups whose Dhaka date is before today's Dhaka date (FR4.1).
- Today: own Planned follow-ups whose Dhaka date is today's, at any hour (FR4.2).
- Upcoming: own Planned follow-ups whose Dhaka date is after today's (FR4.3).
- Dhaka calendar days start at 00:00 Dhaka time (FR6.2, A4); no weekend rule (A6).
- All times stored in UTC and shown in Dhaka time (FR6.1, NFR4).
- Each list is paged, 50 items per page by default, with a `page` parameter, sorted by scheduled time with a stable order (NFR7).
- Worklist screen with Overdue, Today and Upcoming, keyboard use and 375 px layout (NFR9, via Epic 1 base).

**Requirement mappings**

| Requirement | Mapping |
|---|---|
| FR4.1 | Overdue list |
| FR4.2 | Today list |
| FR4.3 | Upcoming list |
| FR6.1 | Dhaka display |
| FR6.2 | Dhaka calendar days |
| NFR4 | UTC storage, Dhaka display |
| NFR7 | Paging and stable order |
| A4 | UTC+6, no daylight saving |
| A6 | No weekend restriction |

**Dependencies**

Epic 3 (planned follow-ups exist and can be listed).

**Completion criteria**

- A follow-up dated yesterday in Dhaka appears in Overdue only; one dated today appears in Today at any hour; one dated tomorrow appears in Upcoming only (FR4.1, FR4.2, FR4.3, FR6.2).
- A UTC instant of 2026-12-18 17:30 shows as 2026-12-18 23:30 Dhaka (NFR4).
- With 120 items, page 1 returns 50, page 3 returns 20, and the order is stable (NFR7).
- A salesperson never sees another salesperson's follow-ups (FR5.1 via Epic 1).
- The worklist's main flow runs with keyboard input only at 375 px (NFR9).

### Epic 5: Manager numbers and lead history

**Objective**

Managers see each salesperson's Overdue count and Done count for the current week, and anyone permitted can read each lead's full, append-only history.

**Scope**

- Team page for managers: per salesperson, Overdue count (FR4.1) and Done-this-week count (FR7.2) (FR7.1).
- Weekly window: Sunday 00:00:00 to the following Sunday 00:00:00 (exclusive), Dhaka time, containing the current Dhaka date; every day counts; a Done follow-up counts by its completion timestamp (FR7.2, BR9).
- Lead history view in order: creation, planned, rescheduled (old and new Dhaka date and time), Done (with outcome), Cancelled (with reason), reassignment (from, to); each entry shows the acting user and time (FR8.1).
- History is append-only: no edit or delete through the application or the database (FR8.2, BR10).
- Statistics are computed on read (SRS, architecture ADR-7).

**Requirement mappings**

| Requirement | Mapping |
|---|---|
| FR7.1 | Team page, per-salesperson counts |
| FR7.2 | Weekly window by completion timestamp |
| FR8.1 | Lead history view, ordered entries with actor and time |
| FR8.2 | Append-only history |
| BR9 | Weekly window rule |
| BR10 | Append-only history |

**Dependencies**

Epic 2 (creation and reassignment events). Epic 3 (planned, rescheduled, Done and Cancelled events) and Epic 4 (Overdue count rule).

**Completion criteria**

- A manager sees Overdue and Done-this-week counts for every salesperson; a salesperson's request for the team page returns 403 (FR7.1).
- The example in FR7.2 holds: a Done follow-up completed on Sunday 13 December 2026 00:00 counts in the window for 16 December; one completed on Sunday 20 December 2026 00:00 does not (FR7.2).
- The lead history shows every entry type in order, with actor and time (FR8.1).
- An attempt to edit or delete a history entry through the application or the database is refused (FR8.2).
- Tests named after each acceptance criterion and edge case (team practice).

## 3. Dependencies and Sequence

### 3.1 Dependency order

1. Epic 1 is first; every other epic needs its checks and base layout.
2. Epic 2 needs Epic 1 for roles and checks.
3. Epic 3 needs Epic 1 and Epic 2 (lead owner and the lead reassignment path). Epic 2 does not need Epic 3.
4. Epic 4 needs Epic 3 (planned follow-ups exist).
5. Epic 5 needs Epic 2 and Epic 3 (events) and Epic 4 (Overdue count rule).

### 3.2 Follow-up move on reassignment (FR5.4, FR5.5)

- Accepted deferred dependency: the follow-up part of reassignment is implemented in Epic 3, not Epic 2.
- Direction of dependency: Epic 3 depends on Epic 2. Epic 2 does not depend on Epic 3, so there is no circular implementation dependency.
- Epic 2 delivers the lead owner change on its own. Epic 3 adds the follow-up move in the same transaction and owns the completion criteria CR-3.9 to CR-3.12, which verify FR5.4 and FR5.5.
- Epic 3 is not complete until CR-3.9 to CR-3.12 pass. The requirement IDs are unchanged.

## 4. Requirement Mapping Summary

| Requirement | Epic |
|---|---|
| FR1.1 | 2 |
| FR1.2 | 2 |
| FR2.1 | 3 |
| FR2.2 | 3 |
| FR2.3 | 3 |
| FR3.1 | 3 |
| FR3.2 | 3 |
| FR3.3 | 3 |
| FR3.4 | 3 |
| FR4.1 | 4 |
| FR4.2 | 4 |
| FR4.3 | 4 |
| FR5.1 | 1 (checked in 3, 4, 5) |
| FR5.2 | 1 (checked in 2, 5) |
| FR5.3 | 2 (lead path) |
| FR5.4 | 3 (follow-up move, criteria CR-3.9, CR-3.10, CR-3.12; section 3.2) |
| FR5.5 | 3 (criterion CR-3.11; section 3.2) |
| FR6.1 | 4 |
| FR6.2 | 4 |
| FR7.1 | 5 |
| FR7.2 | 5 |
| FR8.1 | 5 |
| FR8.2 | 5 |
| NFR1 | 3 (also applies to the lead path in 2) |
| NFR2 | 1 |
| NFR3 | 1 |
| NFR4 | 4 |
| NFR5 | 1 |
| NFR6 | 1 (reported in every epic) |
| NFR7 | 4 |
| NFR8 | 1 |
| NFR9 | 1 (verified in 3 and 4) |
| NFR10 | 1 |
| NFR11 | 1 |

## 5. Coverage Verification

- Functional requirements: 23 (FR1.1 to FR8.2). Every one is in the table in section 4 and in at least one epic's scope.
- Non-functional requirements: 11 (NFR1 to NFR11). Every one is in the table in section 4.
- Constraints C1 to C5 and assumptions A1 to A6 are carried as context: A1 in Epic 1; A2 in Epic 2; A3 and A5 in Epic 3; A4 and A6 in Epic 4; C2 (local only) and C3 (user commits) apply to all epics and are not epic scope; C4 (stack) is decided in the PRD; C1 and C5 are context.
- No epic adds scope. Out-of-scope items (automatic assignment, teams, SMS, email, quotations, lead notes, corrections, hosted deployment, CI) appear in no epic.
- Epic count (5) and epic names match the approved PRD section 8.

## 6. Open Items

- OQ2: the detailed spec on another machine is not reviewed; epics may change when it is read.
- OQ3: WCAG level not set; no accessibility epic task is added.
- The stories stage (next) writes the Given / When / Then acceptance criteria for each epic.
