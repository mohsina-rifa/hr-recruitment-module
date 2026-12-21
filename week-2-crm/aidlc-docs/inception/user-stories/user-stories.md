# CRM Project 2, Sales Follow-ups: User Stories

BMAD agent: Product Owner (Sarah)
Status: version 1.1, approved by the user at the User Stories gate (2026-12-19) after the mandatory product-lead review (READY). Six minor review findings are accepted as recorded risk (R-01 to R-06). Story IDs are written without a hyphen (for example US3.8) so the traceability check reads them. Built from the five approved epics (epics.md version 1.1), the approved SRS (version 1.1), the approved PRD (version 1.1) and the approved personas (version 1.0). The SRS and scope are preserved; no requirement ID is added, removed or renumbered. QA checkpoints follow after approval.

## Change Log

| Date | Version | Description | Author |
|---|---|---|---|
| 2026-12-21 | 1.5 | Restored AC1.5.5 (approved, message efd9ca7a). Implemented minimal lead search (names and follow-up notes, case-insensitive, Bangla and English as written, role-scoped and paged) to satisfy the approved NFR8 search clause. Count is 135 acceptance criteria again. | AI-DLC scope correction |
| 2026-12-21 | 1.3 | Scope correction, not a requirement removal: AC1.5.5 (search) removed. The question paper, the PRD and the SRS contain no search requirement. NFR8 in the approved SRS is unchanged, but its search clause (a Bangla name found by a search) has no acceptance criterion after this correction and is not built; raised for approval. All other IDs preserved; the count is 134 acceptance criteria. Approved by the user (message 398a5af4). | AI-DLC scope correction |
| 2026-12-19 | 1.1 | Approved at the User Stories gate. Product-lead review READY; minor findings R-01 to R-06 accepted as risk. Story IDs changed from US-3.8 to US3.8 form for the traceability check; no story, criterion or requirement changed. | Product Owner (Sarah) |
| 2026-12-19 | 1.0 | First full draft: 27 stories across the five epics, each with at least five Given / When / Then acceptance criteria. Coverage of 23 FR and 11 NFR verified (section 4). PO master checklist run once; substantive findings resolved (section 5). | Product Owner (Sarah) |
| 2026-12-19 | 1.2 | Compatibility correction approved by the user (message 9a000787): the 135 acceptance criteria renamed from AC1 to AC{epic}.{story}.{criterion} (for example US1.1 AC1 is AC1.1.1). Identifiers only: requirement wording, story content, criteria and test coverage are unchanged. The US3.3 AC5 row, missing from the Excel copy, was added to user-stories.xlsx. | Product Owner (Sarah) |

## 1. How to Read This Document

- Each story names one persona (Salesperson or Sales Manager, from personas.md) or, for set-up stories, the trainer or assessor named in PRD section 2. This is not a new persona.
- Each story has at least five acceptance criteria in Given / When / Then form. Each criterion is tested; the team practice names each test after its criterion.
- Story IDs are US, the epic number, a dot and the story number (for example US3.8). Requirement IDs are used exactly as written in `requirements.md`, the SRS and the epics.
- Deferred dependency: FR5.4 and FR5.5 (the follow-up part of reassignment) are tracked under Epic 3 (stories US3.8 and US3.9), as accepted in epics.md version 1.1.

## 2. Stories by Epic

### Epic 1: Foundation and access

#### US1.1 Run the whole system locally from a fresh clone

- **Persona:** Trainer or assessor (PRD section 2)
- **As a** trainer, **I want** to start the whole system with one command on a fresh clone, **so that** I can try it without setting up anything by hand.
- **Requirements:** NFR5, C2
- **Epic:** 1
- **Acceptance criteria:**
  - AC1.1.1: Given a fresh clone with Docker installed, When I run `docker compose up`, Then every service (application, database) builds and starts.
  - AC1.1.2: Given a fresh clone with no `.env` file, When I run `make install` and `make test`, Then both finish without any manual database or environment setup.
  - AC1.1.3: Given the application has started for the first time, When I open the login page, Then seed data is present so the app can be tried at once.
  - AC1.1.4: Given the schema has changed, When the application starts, Then the schema is created or updated by migrations only.
  - AC1.1.5: Given the project is run, When I inspect where it runs, Then it runs locally only and no hosted deployment or CI pipeline is required.

#### US1.2 Log in with a role

- **Persona:** Salesperson; Sales Manager
- **As a** salesperson or manager, **I want** to log in with my email and password, **so that** the system shows only what my role allows.
- **Requirements:** A1, NFR2, NFR10
- **Epic:** 1
- **Acceptance criteria:**
  - AC1.2.1: Given a user with a valid email and password, When I log in, Then I am signed in with exactly one role, Manager or Salesperson.
  - AC1.2.2: Given a wrong password, When I log in, Then the system returns 401 and I stay signed out.
  - AC1.2.3: Given a request with no credentials, When it calls any protected route, Then the system returns 401.
  - AC1.2.4: Given a stored password, When I inspect the database, Then the password is stored as a hash, never as plain text.
  - AC1.2.5: Given a login attempt, When the system writes its logs, Then no password or token appears in the logs.

#### US1.3 Enforce role and ownership on every route

- **Persona:** Salesperson; Sales Manager
- **As a** user, **I want** every route to check my role and my ownership on the server, **so that** nobody sees or changes another user's records.
- **Requirements:** FR5.1, FR5.2, NFR2
- **Epic:** 1
- **Acceptance criteria:**
  - AC1.3.1: Given I am a salesperson, When I request another salesperson's lead or follow-up, Then the system returns 404.
  - AC1.3.2: Given I am a manager, When I request any lead or follow-up, Then the system returns it.
  - AC1.3.3: Given I am a salesperson, When I call a manager-only action, Then the system returns 403.
  - AC1.3.4: Given I am a manager, When I call a salesperson-only action (planning, Done, cancel, reschedule), Then the system returns 403.
  - AC1.3.5: Given a request that passes the role check, When the server checks ownership, Then the check is done on the server and cannot be skipped by the screen.

#### US1.4 Reject bad input with a clear error and no crash

- **Persona:** Salesperson; Sales Manager
- **As a** user, **I want** a clear message when I send bad input, **so that** I know what to fix and the system never shows an internal error.
- **Requirements:** NFR3
- **Epic:** 1
- **Acceptance criteria:**
  - AC1.4.1: Given a request with a missing or invalid field, When it is sent, Then the system returns 422 naming each bad field.
  - AC1.4.2: Given a request that conflicts with the current data, When it is sent, Then the system returns 409 with a clear message.
  - AC1.4.3: Given any input, When the server checks it, Then every input is checked on the server, not only on the screen.
  - AC1.4.4: Given an unexpected server error, When it happens, Then no stack trace reaches the user.
  - AC1.4.5: Given a bad input, When the response is returned, Then the response body is checked in the API test (one good and one bad input per endpoint).

#### US1.5 Use the screen with the keyboard, at phone width, in Bangla or English

- **Persona:** Salesperson; Sales Manager
- **As a** user, **I want** the screen to use plain labels, keyboard input and a narrow layout, **so that** I can work on a small screen and read Bangla or English names unchanged.
- **Requirements:** NFR8, NFR9
- **Epic:** 1
- **Acceptance criteria:**
  - AC1.5.1: Given the login page, When I use only the keyboard, Then I can log in and reach every main page.
  - AC1.5.2: Given a screen width of 375 px, When I open any main page, Then it is readable and no content is cut off.
  - AC1.5.3: Given a label on the screen, When I read it, Then it is plain text with no decorative text.
  - AC1.5.4: Given a lead named in Bangla, When I save and list it, Then the name is shown unchanged.
  - AC1.5.5: Given a note written in English and Bangla, When I search for it, Then the text matches as written.

#### US1.6 Report coverage, keep secrets out of Git and logs

- **Persona:** Trainer or assessor (PRD section 2)
- **As a** trainer, **I want** coverage reports per part and no secrets in the project, **so that** I can check quality and trust the repository.
- **Requirements:** NFR6, NFR10, NFR11
- **Epic:** 1
- **Acceptance criteria:**
  - AC1.6.1: Given the test command runs, When it finishes, Then it writes a coverage report for the API and for the web screen.
  - AC1.6.2: Given the API coverage, When it is measured, Then it is at least 80% line coverage.
  - AC1.6.3: Given the web screen coverage, When it is measured, Then it is at least 65% line coverage.
  - AC1.6.4: Given the project files, When they are inspected, Then no secret is committed and `.env.example` lists every setting with fake values.
  - AC1.6.5: Given the logs, When they are inspected, Then they hold no password, token or personal data.

### Epic 2: Leads and assignment

#### US2.1 Create a lead and assign one owner

- **Persona:** Sales Manager
- **As a** manager, **I want** to create a lead and assign it to one salesperson, **so that** every lead has a clear owner.
- **Requirements:** FR1.1, A2
- **Epic:** 2
- **Acceptance criteria:**
  - AC2.1.1: Given I am a manager, When I create a lead with one salesperson as owner, Then the lead is saved with that owner.
  - AC2.1.2: Given a lead, When I try to store a second owner, Then the system keeps exactly one owner.
  - AC2.1.3: Given a lead created without an owner, When I submit it, Then the system returns 422 naming the field `assignee`.
  - AC2.1.4: Given a lead is created, When I open its history, Then the creation is recorded with my name and the time.
  - AC2.1.5: Given a lead with an owner, When I view it, Then the owner's name is shown.

#### US2.2 Refuse lead creation by a salesperson

- **Persona:** Salesperson
- **As a** salesperson, **I want** the system to refuse lead creation, **so that** only managers manage the lead book.
- **Requirements:** FR1.2
- **Epic:** 2
- **Acceptance criteria:**
  - AC2.2.1: Given I am a salesperson, When I create a lead, Then the system returns 403.
  - AC2.2.2: Given the 403 refusal, When I check the lead list, Then no lead was created.
  - AC2.2.3: Given I am a salesperson, When I open the lead creation form, Then the system does not offer it.
  - AC2.2.4: Given the refusal, When the response is returned, Then the body names the refusal and not a stack trace.
  - AC2.2.5: Given the API test, When the salesperson calls the create endpoint with good and with bad input, Then both return 403 and the body is checked.

#### US2.3 Reassign a lead to another salesperson

- **Persona:** Sales Manager
- **As a** manager, **I want** to move a lead to another salesperson, **so that** the lead has the right owner.
- **Requirements:** FR5.3, A2, NFR1 (lead owner change)
- **Epic:** 2
- **Acceptance criteria:**
  - AC2.3.1: Given a lead with an owner, When I reassign it to another salesperson, Then the new owner is stored and the change is recorded in history.
  - AC2.3.2: Given a lead, When I reassign it to its current owner, Then the system returns 422 naming `assignee`.
  - AC2.3.3: Given a lead with no Planned follow-ups, When I reassign it, Then the reassignment succeeds.
  - AC2.3.4: Given a reassignment target that is a manager, When I submit it, Then the system refuses it.
  - AC2.3.5: Given two managers reassign the same lead at the same time, When both requests reach the server, Then the lead row is locked and only one owner change is applied, with the second request seeing the new owner.

#### US2.4 See only the leads each role may see

- **Persona:** Salesperson; Sales Manager
- **As a** user, **I want** the lead list to show only the leads I may see, **so that** a salesperson sees their own leads and a manager sees all leads.
- **Requirements:** FR5.1, FR5.2
- **Epic:** 2
- **Acceptance criteria:**
  - AC2.4.1: Given I am a salesperson, When I open the lead list, Then I see only leads I own.
  - AC2.4.2: Given I am a manager, When I open the lead list, Then I see all leads.
  - AC2.4.3: Given I am a salesperson, When I open a lead owned by another salesperson, Then the system returns 404.
  - AC2.4.4: Given a lead is reassigned to me, When I open the lead list, Then the lead appears for me.
  - AC2.4.5: Given a lead is reassigned away from me, When I open the lead list, Then the lead no longer appears for me.

### Epic 3: Follow-up planning and lifecycle

#### US3.1 Plan a Call or a Meeting on my lead

- **Persona:** Salesperson
- **As a** salesperson, **I want** to plan a call or meeting on my lead, **so that** I remember to contact the customer.
- **Requirements:** FR2.1, A3
- **Epic:** 3
- **Acceptance criteria:**
  - AC3.1.1: Given I own a lead, When I plan a Call with a date, a start time and a note, Then the follow-up is saved as Planned.
  - AC3.1.2: Given I own a lead, When I plan a Meeting with a date, a start time and a note, Then the follow-up is saved as Planned with the same rules as a Call.
  - AC3.1.3: Given a follow-up with an empty note, When I submit it, Then the system returns 422 naming the note field.
  - AC3.1.4: Given I am a manager, When I plan a follow-up, Then the system returns 403.
  - AC3.1.5: Given another salesperson's lead, When I plan a follow-up on it, Then the system returns 404.

#### US3.2 Refuse a follow-up in the past (Dhaka time)

- **Persona:** Salesperson
- **As a** salesperson, **I want** the system to refuse a time that has already passed, **so that** no follow-up is planned in the past.
- **Requirements:** FR2.2, A4, A5, FR6.1
- **Epic:** 3
- **Acceptance criteria:**
  - AC3.2.1: Given the current Dhaka time is 10:30, When I plan a follow-up at 10:29 on the same Dhaka day, Then the system returns 422 naming `scheduled_at`.
  - AC3.2.2: Given the current Dhaka time is 10:30:20, When I plan a follow-up at 10:30 on the same Dhaka day, Then the system returns 422, because seconds are ignored and 10:30 is not after 10:30.
  - AC3.2.3: Given the current Dhaka time is 10:30:20, When I plan a follow-up at 10:31 on the same Dhaka day, Then the follow-up is saved.
  - AC3.2.4: Given a time that is in the past by one day, When I plan it, Then the system returns 422 naming `scheduled_at`.
  - AC3.2.5: Given a time in UTC that corresponds to a Dhaka time in the future, When I plan it, Then the Dhaka time is used for the check.

#### US3.3 Refuse a clash, including concurrent requests

- **Persona:** Salesperson
- **As a** salesperson, **I want** the system to refuse a second Planned follow-up at the same Dhaka date and minute, **so that** I never double-book myself, even if two requests arrive together.
- **Requirements:** FR2.3, NFR1, A5, R-09
- **Epic:** 3
- **Acceptance criteria:**
  - AC3.3.1: Given I have a Planned follow-up on 20 December at 14:00 Dhaka, When I plan another Planned follow-up at the same date and minute, Then the system returns 409 naming the existing follow-up.
  - AC3.3.2: Given I have a Planned Call at 14:00, When I plan a Meeting at 14:00, Then the system returns 409, because Calls and Meetings clash alike.
  - AC3.3.3: Given I have a Planned follow-up at 14:00, When I plan a follow-up at 14:01, Then the system saves it, because the rule compares the start minute.
  - AC3.3.4: Given two requests for the same owner, date and minute arrive at the same moment, When the server processes them, Then exactly one returns 201 and the other returns 409.
  - AC3.3.5: Given a salesperson's planning request is refused for a clash, When the 409 is returned, Then it names only the ID and time of their own conflicting follow-up. Given a manager's reassignment is refused for a clash (US3.8), When the 409 is returned, Then it names the conflicting follow-up's ID, time and owner (R-09).

#### US3.4 Mark a Planned follow-up Done with an outcome

- **Persona:** Salesperson
- **As a** salesperson, **I want** to mark a follow-up Done with its outcome, **so that** the record shows what happened.
- **Requirements:** FR3.1, BR4
- **Epic:** 3
- **Acceptance criteria:**
  - AC3.4.1: Given a Planned follow-up on my lead, When I mark it Done with a non-empty outcome, Then it becomes Done and the outcome is saved.
  - AC3.4.2: Given a Planned follow-up, When I mark it Done with an empty outcome, Then the system returns 422 naming the outcome field.
  - AC3.4.3: Given a Done follow-up, When I view it, Then the completion time is recorded.
  - AC3.4.4: Given I am a manager, When I mark a follow-up Done, Then the system returns 403.
  - AC3.4.5: Given a Done follow-up, When I open the lead history, Then a Done entry with the outcome and my name is listed.

#### US3.5 Cancel a Planned follow-up with a reason

- **Persona:** Salesperson
- **As a** salesperson, **I want** to cancel a follow-up with a reason, **so that** it no longer appears as open work.
- **Requirements:** FR3.2, BR4
- **Epic:** 3
- **Acceptance criteria:**
  - AC3.5.1: Given a Planned follow-up on my lead, When I cancel it with a non-empty reason, Then it becomes Cancelled and the reason is saved.
  - AC3.5.2: Given a Planned follow-up, When I cancel it with an empty reason, Then the system returns 422 naming the reason field.
  - AC3.5.3: Given a Cancelled follow-up, When I view the worklist, Then it is no longer listed as Overdue, Today or Upcoming.
  - AC3.5.4: Given I am a manager, When I cancel a follow-up, Then the system returns 403.
  - AC3.5.5: Given a Cancelled follow-up, When I open the lead history, Then a Cancelled entry with the reason and my name is listed.

#### US3.6 Keep Done and Cancelled follow-ups locked

- **Persona:** Salesperson
- **As a** salesperson, **I want** Done and Cancelled follow-ups to be locked, **so that** the recorded outcome cannot be quietly changed.
- **Requirements:** FR3.3, BR4
- **Epic:** 3
- **Acceptance criteria:**
  - AC3.6.1: Given a Done follow-up, When I try to change its outcome, Then the system returns 409 and the outcome is unchanged.
  - AC3.6.2: Given a Cancelled follow-up, When I try to change its reason, Then the system returns 409 and the reason is unchanged.
  - AC3.6.3: Given a Done follow-up, When I try to reschedule it, Then the system returns 409.
  - AC3.6.4: Given a locked follow-up, When I try to change it directly in the database, Then the database refuses the change.
  - AC3.6.5: Given corrections are not supported, When I look for a correction action, Then none is offered on a Done or Cancelled follow-up.

#### US3.7 Reschedule a Planned follow-up and keep its history

- **Persona:** Salesperson
- **As a** salesperson, **I want** to move a Planned follow-up to a new time, **so that** the plan matches the customer's availability and the old time is still on record.
- **Requirements:** FR3.4, FR2.2, FR2.3, R-10, FR8.1
- **Epic:** 3
- **Acceptance criteria:**
  - AC3.7.1: Given a Planned follow-up, When I reschedule it to a future Dhaka date and time, Then the new time is saved and the history keeps the old and new values.
  - AC3.7.2: Given an Overdue follow-up, When I reschedule it to a time that is still in the past, Then the system returns 422 naming `scheduled_at` (R-10).
  - AC3.7.3: Given a Planned follow-up at 14:00, When I reschedule it to 14:00 on the same date, Then the follow-up is not refused as a clash with itself.
  - AC3.7.4: Given a Planned follow-up, When I reschedule it to a time that clashes with another of my Planned follow-ups, Then the system returns 409 naming the other follow-up.
  - AC3.7.5: Given a rescheduled follow-up, When I open the lead history, Then a rescheduled entry shows the old and new Dhaka date and time, my name and the time of the change.

#### US3.8 Move Planned follow-ups on reassignment, or refuse the whole change (deferred from Epic 2)

- **Persona:** Sales Manager
- **As a** manager, **I want** a lead's Planned follow-ups to move with the lead, or the whole reassignment to be refused, **so that** no follow-up is lost or left half-moved.
- **Requirements:** FR5.4, NFR1, R-09 (deferred dependency tracked under Epic 3 per epics.md section 3.2; completion criterion CR-3.9 to CR-3.10 and CR-3.12)
- **Epic:** 3
- **Acceptance criteria:**
  - AC3.8.1: Given a lead with Planned follow-ups and a receiving salesperson with no clashes, When I reassign the lead, Then all its Planned follow-ups move to the new owner in the same change (CR-3.9 counterpart, no clash).
  - AC3.8.2: Given one Planned follow-up of the lead clashes with the receiving salesperson's Planned follow-up, When I reassign the lead, Then the system returns 409, names that clash with its ID, time and owner, and no owner or follow-up changes (CR-3.9).
  - AC3.8.3: Given several Planned follow-ups of the lead and more than one clash, When I reassign the lead, Then the 409 names every clash and no follow-up moves (CR-3.10).
  - AC3.8.4: Given two concurrent reassignments that would clash, When both are processed, Then one succeeds and the other returns 409 (CR-3.12, NFR1).
  - AC3.8.5: Given a reassignment is refused, When I open the lead history, Then no reassignment entry is recorded for the refused change.

#### US3.9 Keep the original owner on Done and Cancelled follow-ups (deferred from Epic 2)

- **Persona:** Sales Manager
- **As a** manager, **I want** Done and Cancelled follow-ups to keep their original salesperson when a lead is reassigned, **so that** the record of who did the work stays true.
- **Requirements:** FR5.5 (deferred dependency tracked under Epic 3; completion criterion CR-3.11)
- **Epic:** 3
- **Acceptance criteria:**
  - AC3.9.1: Given a Done follow-up of a lead, When I reassign the lead, Then the Done follow-up keeps the original salesperson (CR-3.11).
  - AC3.9.2: Given a Cancelled follow-up of a lead, When I reassign the lead, Then the Cancelled follow-up keeps the original salesperson (CR-3.11).
  - AC3.9.3: Given a lead with a mix of Done, Cancelled and Planned follow-ups, When I reassign it, Then only the Planned follow-ups move.
  - AC3.9.4: Given a reassignment, When I open a Done follow-up, Then it shows the original salesperson's name.
  - AC3.9.5: Given a reassignment moved a Planned follow-up, When the follow-up is later Done, Then the Done follow-up is recorded under the new owner, the owner at completion.

### Epic 4: Worklist and time

#### US4.1 See my Overdue follow-ups

- **Persona:** Salesperson
- **As a** salesperson, **I want** to see my Planned follow-ups whose day has passed, **so that** I can catch up on missed calls.
- **Requirements:** FR4.1, FR5.1
- **Epic:** 4
- **Acceptance criteria:**
  - AC4.1.1: Given a Planned follow-up dated yesterday in Dhaka, When I open the worklist, Then it appears in Overdue.
  - AC4.1.2: Given a Done or Cancelled follow-up dated yesterday, When I open the worklist, Then it does not appear in Overdue.
  - AC4.1.3: Given a Planned follow-up on another salesperson's lead, When I open the worklist, Then it does not appear.
  - AC4.1.4: Given no Overdue follow-ups, When I open the worklist, Then the Overdue list is empty and says so in plain text.
  - AC4.1.5: Given an Overdue follow-up, When I open it, Then I can reschedule it (to a future time) or mark it Done or Cancelled.

#### US4.2 See Today and Upcoming on Dhaka calendar days

- **Persona:** Salesperson
- **As a** salesperson, **I want** Today and Upcoming to follow the Dhaka calendar day, **so that** a follow-up is never in the wrong list at midnight.
- **Requirements:** FR4.2, FR4.3, FR6.2
- **Epic:** 4
- **Acceptance criteria:**
  - AC4.2.1: Given it is 00:00:00 Dhaka time on 20 December, When I open the worklist, Then a follow-up dated 20 December appears in Today, at any hour.
  - AC4.2.2: Given it is 23:59 Dhaka time on 19 December, When I open the worklist, Then a follow-up dated 20 December appears in Upcoming, not Today.
  - AC4.2.3: Given a follow-up dated 21 December, When I open the worklist, Then it appears in Upcoming.
  - AC4.2.4: Given the Dhaka day changes while I am on the page, When I refresh, Then the lists are judged on the new Dhaka day.
  - AC4.2.5: Given a weekend day, When I open the worklist, Then weekend follow-ups appear in their day's list, with no weekend rule applied (A6).

#### US4.3 Show every time in Dhaka time

- **Persona:** Salesperson; Sales Manager
- **As a** user, **I want** every time shown in Dhaka time, **so that** I read the same time the system uses.
- **Requirements:** FR6.1, NFR4
- **Epic:** 4
- **Acceptance criteria:**
  - AC4.3.1: Given a follow-up stored at 17:30 UTC on 18 December, When I view it, Then it shows 23:30 on 18 December in Dhaka time.
  - AC4.3.2: Given any date and time on the screen, When I read it, Then it is labelled or shown in Dhaka time (UTC+6).
  - AC4.3.3: Given a follow-up time, When it is stored, Then it is stored in UTC.
  - AC4.3.4: Given a daylight-saving change elsewhere, When I view a time, Then Dhaka time shows UTC+6 with no change (A4).
  - AC4.3.5: Given the history entries, When I view them, Then their times are also in Dhaka time.

#### US4.4 Page long lists in a stable order

- **Persona:** Salesperson; Sales Manager
- **As a** user, **I want** long lists split into pages in a stable order, **so that** I can move through them without items jumping around.
- **Requirements:** NFR7
- **Epic:** 4
- **Acceptance criteria:**
  - AC4.4.1: Given 120 items, When I open page 1, Then it shows 50 items.
  - AC4.4.2: Given 120 items, When I open page 3, Then it shows 20 items.
  - AC4.4.3: Given the same list opened twice, When I compare the order, Then the order is the same both times, sorted by scheduled time.
  - AC4.4.4: Given a page number beyond the last page, When I request it, Then the system returns an empty page or a clear 404, not a crash.
  - AC4.4.5: Given a list, When I do not give a page number, Then page 1 is shown.

### Epic 5: Manager numbers and lead history

#### US5.1 See each salesperson's Overdue count

- **Persona:** Sales Manager
- **As a** manager, **I want** to see how many Overdue follow-ups each salesperson has, **so that** I know who is behind.
- **Requirements:** FR7.1, FR4.1
- **Epic:** 5
- **Acceptance criteria:**
  - AC5.1.1: Given two salespeople with Overdue follow-ups, When I open the team page, Then each salesperson's Overdue count is shown.
  - AC5.1.2: Given a salesperson with no Overdue follow-ups, When I open the team page, Then the count shows zero.
  - AC5.1.3: Given I am a salesperson, When I open the team page, Then the system returns 403.
  - AC5.1.4: Given a follow-up is Done, When I open the team page, Then it no longer counts as Overdue.
  - AC5.1.5: Given a team page is shown, When the API test calls it with good and bad input, Then the status code and body are checked.

#### US5.2 See each salesperson's Done count for the week (Sunday to Sunday, Dhaka)

- **Persona:** Sales Manager
- **As a** manager, **I want** the Done count for the current week, **so that** I can see each salesperson's output over the same window.
- **Requirements:** FR7.2, BR9, FR6.2
- **Epic:** 5
- **Acceptance criteria:**
  - AC5.2.1: Given it is Wednesday 16 December 2026 in Dhaka, When I open the team page, Then the window runs from Sunday 13 December 2026 00:00 to Sunday 20 December 2026 00:00, exclusive.
  - AC5.2.2: Given a follow-up completed on Sunday 13 December 2026 at 00:00 Dhaka, When I open the team page, Then it is counted in the window.
  - AC5.2.3: Given a follow-up completed on Sunday 20 December 2026 at 00:00 Dhaka, When I open the team page, Then it is not counted in the current window.
  - AC5.2.4: Given a follow-up completed on a Saturday in the window, When I open the team page, Then it is counted, because every day counts.
  - AC5.2.5: Given a follow-up that was planned in the window but completed after it, When I open the team page, Then it is counted in the window of its completion time, not its planned time.

#### US5.3 Read a lead's history in order

- **Persona:** Sales Manager; Salesperson
- **As a** manager or salesperson, **I want** to read the full history of a lead in order, **so that** I know what happened and who did it.
- **Requirements:** FR8.1, A2, BR10
- **Epic:** 5
- **Acceptance criteria:**
  - AC5.3.1: Given a lead with several events, When I open its history, Then the entries appear in the order they happened.
  - AC5.3.2: Given a history entry, When I read it, Then it shows the acting user and the time.
  - AC5.3.3: Given a reassignment, When I read the history, Then it shows the owner it moved from and to.
  - AC5.3.4: Given a Done, Cancelled or rescheduled follow-up, When I read the history, Then the outcome, reason or old and new time is shown.
  - AC5.3.5: Given a salesperson, When I open the history of another salesperson's lead, Then the system returns 404.

#### US5.4 Keep history append-only

- **Persona:** Sales Manager; Salesperson
- **As a** user, **I want** history entries to be permanent, **so that** the record of a lead cannot be changed after the fact.
- **Requirements:** FR8.2, BR10
- **Epic:** 5
- **Acceptance criteria:**
  - AC5.4.1: Given a history entry, When I try to edit it through the application, Then the system refuses the change.
  - AC5.4.2: Given a history entry, When I try to delete it through the application, Then the system refuses the deletion.
  - AC5.4.3: Given a history entry, When I try to change it directly in the database, Then the database refuses the change.
  - AC5.4.4: Given a history entry, When I try to delete it directly in the database, Then the database refuses the deletion.
  - AC5.4.5: Given a new action on a lead, When it is saved, Then exactly one new history entry is added and no earlier entry changes.

## 3. Coverage of Requirements

### 3.1 Functional requirements (23)

| Requirement | Story | Epic |
|---|---|---|
| FR1.1 | US2.1 | 2 |
| FR1.2 | US2.2 | 2 |
| FR2.1 | US3.1 | 3 |
| FR2.2 | US3.2 | 3 |
| FR2.3 | US3.3, US3.7 | 3 |
| FR3.1 | US3.4 | 3 |
| FR3.2 | US3.5 | 3 |
| FR3.3 | US3.6 | 3 |
| FR3.4 | US3.7 | 3 |
| FR4.1 | US4.1, US5.1 | 4, 5 |
| FR4.2 | US4.2 | 4 |
| FR4.3 | US4.2 | 4 |
| FR5.1 | US1.3, US2.4 | 1, 2 |
| FR5.2 | US1.3, US2.4 | 1, 2 |
| FR5.3 | US2.3 | 2 |
| FR5.4 | US3.8 (deferred, tracked under Epic 3) | 3 |
| FR5.5 | US3.9 (deferred, tracked under Epic 3) | 3 |
| FR6.1 | US3.2, US4.3 | 3, 4 |
| FR6.2 | US4.2, US5.2 | 4, 5 |
| FR7.1 | US5.1 | 5 |
| FR7.2 | US5.2 | 5 |
| FR8.1 | US3.7, US5.3 | 3, 5 |
| FR8.2 | US5.4 | 5 |

### 3.2 Non-functional requirements (11)

| Requirement | Story | Epic |
|---|---|---|
| NFR1 | US2.3, US3.3, US3.8 | 2, 3 |
| NFR2 | US1.2, US1.3 | 1 |
| NFR3 | US1.4 | 1 |
| NFR4 | US4.3 | 4 |
| NFR5 | US1.1 | 1 |
| NFR6 | US1.6 | 1 |
| NFR7 | US4.4 | 4 |
| NFR8 | US1.5 | 1 |
| NFR9 | US1.5 | 1 |
| NFR10 | US1.2, US1.6 | 1 |
| NFR11 | US1.6 | 1 |

### 3.3 Other IDs used

- A1 (US1.2), A2 (US2.1, US2.3, US5.3), A3 (US3.1), A4 (US3.2, US4.3), A5 (US3.2, US3.3), A6 (US4.2).
- BR3 is covered by US3.3; BR4 by US3.4, US3.5, US3.6; BR6 by US2.3, US3.8; BR9 by US5.2; BR10 by US5.3, US5.4.
- R-09 by US3.3, US3.8; R-10 by US3.7.
- C1 to C5 are context (epics.md section 5); C2 is covered by US1.1.

## 4. Priority Areas Check

| Priority area from the request | Stories |
|---|---|
| Scheduling conflicts | US3.3, US3.7 |
| Concurrent requests | (AC2.3.5), (AC3.3.4), (AC3.8.4) |
| Atomic reassignment | US2.3 (lead path), US3.8 (follow-up move, refusal in full) |
| Terminal status immutability | US3.6, US3.9 |
| Access control | US1.2, US1.3, US2.2, US2.4, (AC3.1.4, AC5.1.5), (AC5.1.3) |
| Dhaka time boundaries | US3.2, US4.2, US4.3, US5.2 |
| Audit history | (AC3.4.5), (AC3.5.5), (AC3.7.5), US5.3, US5.4 |

## 5. PO Master Checklist (run once)

The checklist was run once against this document, the epics, the SRS and the PRD. Brownfield-only sections are not applicable and are not failed. Section 4 (UI/UX) applies because the project has a screen.

| Category | Status | Notes |
|---|---|---|
| 1. Project Setup and Initialization | PASS | US1.1 covers the local set-up, Compose, Makefile targets and seed data. Repository commits are made by the user by hand (C3), so the initial-commit step is recorded as the user's action, not a story. |
| 2. Infrastructure and Deployment | PASS | Local only (C2). No hosted deployment or CI story exists, as required. Migrations and seed data are in US1.1. |
| 3. External Dependencies and Integrations | PASS | None. No email, SMS or payment service is in scope. |
| 4. UI/UX Considerations | PASS with note | Keyboard use and 375 px (US1.5); error states (AC4.1.4, AC4.2.4). WCAG level not set (OQ3), so no accessibility level is claimed. |
| 5. User and Agent Responsibility | PASS | Commits by the user (C3). Code, tests and documents by agents. |
| 6. Feature Sequencing and Dependencies | PASS | Stories follow epic order. Deferred FR5.4 and FR5.5 are in Epic 3 (US3.8, US3.9); Epic 2 has no dependency on Epic 3. |
| 7. Risk Management (Brownfield) | N/A | Greenfield project. |
| 8. MVP Scope Alignment | PASS | All 23 FR and 11 NFR are covered (section 3). No out-of-scope item appears in any story. |
| 9. Documentation and Handoff | PASS | Setup in US1.1 and US1.6. API documentation follows the SRS interface section; it is not a story and adds no requirement. |
| 10. Post-MVP Considerations | PASS | No post-MVP story is included; out-of-scope items are not planned. |

### 5.1 Substantive findings and how they were resolved

1. **Missing edge case for past times at the minute boundary.** A first draft checked only "a time in the past". Resolved: AC3.2.2 covers equal-minute refusal with seconds ignored (FR2.2).
2. **Reassignment story must not claim FR5.4 or FR5.5 in Epic 2.** Resolved: Epic 2 stories cover the lead path only (US2.3); the follow-up move and the Done or Cancelled owner rule are in Epic 3 (US3.8, US3.9).
3. **Rescheduling a follow-up to its own time.** Resolved: AC3.7.3 states that a follow-up is excluded from its own clash check (FR3.4).
4. **Trainer or assessor actor for set-up stories.** Resolved: stated as the PRD section 2 role, not a new persona.
5. **Concurrency coverage was only in one place.** Resolved: concurrent cases are in AC2.3.5, AC3.3.4 and US3.8 AC4.

No blocking finding remains.

## 6. Acceptance Criteria Test Naming

Team practice: every acceptance criterion and every edge case has at least one test, named after it (for example `rejects a past time with the minute boundary`). The test names are written in the QA checkpoints stage, after approval.

## 7. Open Items

- OQ2: the detailed specification on another machine is not reviewed; stories may change when it is read.
- OQ3: WCAG level not set; no accessibility level is claimed.
- The QA checkpoints stage follows approval.
