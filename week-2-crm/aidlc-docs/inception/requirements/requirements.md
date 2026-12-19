# Requirements: CRM Project 2, Sales Follow-ups

BMAD agent: Analyst (Mary)
Status: approved at the Requirements Analysis gate with R-09 and R-10 added (2026-12-18). Covers the review findings R-01 to R-10 and the approved decisions.

## Intent analysis

Acme Tees salespeople promise follow-up calls and forget them, and customers buy elsewhere. The tool must show each salesperson whom to call and when, show overdue work, let a manager reassign a lead with its open follow-ups, and keep a history of every lead. Scope is the eight assignment requirements only (paper "Project 2, Sales Follow-ups"). Not in scope: automatic assignment, teams, SMS, emails, quotations.

Type: new application. Scope: one application with an API, a database and a simple screen. Complexity: standard.

## Roles

- **Salesperson**: manages follow-ups (plans, marks Done, cancels, reschedules) on their own leads only. Sees only their own leads and follow-ups. Cannot create leads.
- **Manager**: views all leads and follow-ups. Creates leads, assigns them, and reassigns them. Does not plan, complete, cancel or reschedule follow-ups.

## Functional requirements

### FR1: Leads

- **FR1.1** A manager creates a lead and assigns it to exactly one salesperson. A lead has exactly one owner at any time.
- **FR1.2** A salesperson cannot create a lead. A request from a salesperson to create one returns 403.

### FR2: Planning a follow-up

- **FR2.1** On a lead, the lead's owner (a salesperson) plans a follow-up with a type (Call or Meeting), a date, a start time and a non-empty note. A new follow-up starts as Planned. A manager's request to plan a follow-up returns 403. Another salesperson's request returns 404.
- **FR2.2** Past times are refused. A follow-up is refused when its scheduled Dhaka date and start time are equal to or earlier than the current Dhaka time at the minute the request is processed. A follow-up at a time later than the current Dhaka minute is accepted. Times are compared to the minute, with seconds ignored. Refusal returns 422 naming the field `scheduled_at`.
- **FR2.3** Clash rule. A follow-up is refused when the lead's owner already has a Planned follow-up with the same Dhaka date and start minute. The check uses the lead owner's schedule, whichever user makes the request. It applies to Calls and Meetings alike. When two requests arrive together, at most one succeeds. A refusal returns 409 and names the existing follow-up. A manager sees that follow-up's ID, scheduled time and owner in the refusal; a salesperson sees only the ID and time of their own follow-up (R-09).

### FR3: Follow-up lifecycle

- **FR3.1** The owner marks a Planned follow-up Done with a non-empty outcome text. The request is accepted only for a Planned follow-up.
- **FR3.2** The owner cancels a Planned follow-up with a non-empty reason. The request is accepted only for a Planned follow-up.
- **FR3.3** A Done or Cancelled follow-up cannot change again: its status, date, time, outcome and reason are locked. A request to change one returns 409. Corrections are not supported.
- **FR3.4** The owner reschedules a Planned follow-up to a new Dhaka date and start time. An Overdue follow-up may only be rescheduled to a future time: the new time must pass FR2.2 (R-10). FR2.2 and FR2.3 apply to the new time, and the follow-up itself is excluded from the clash check. History keeps the old and new values (FR8.1).

### FR4: Views

- **FR4.1** Overdue: a salesperson sees their Planned follow-ups whose Dhaka date is before today's Dhaka date.
- **FR4.2** Today: a salesperson sees Planned follow-ups whose Dhaka date is today's Dhaka date, at any hour. A follow-up due today stays under Today at 11:30 pm.
- **FR4.3** Upcoming: a salesperson sees Planned follow-ups whose Dhaka date is after today's Dhaka date.

### FR5: Access and reassignment

- **FR5.1** A salesperson sees only their own leads and follow-ups. Another salesperson's lead or follow-up returns 404.
- **FR5.2** A manager sees all leads and follow-ups.
- **FR5.3** A manager reassigns a lead to another salesperson (not a manager). Only Planned follow-ups move with it. Reassigning a lead to its current owner returns 422 naming the field `assignee`. A lead with no Planned follow-ups can be reassigned; the reassignment is still recorded in history.
- **FR5.4** Reassignment is atomic. If any moving Planned follow-up clashes (FR2.3) with a Planned follow-up of the receiving salesperson, the whole reassignment is refused with 409, with no partial change. The refusal names every clashing follow-up. The check and the change run in one transaction (NFR1). A manager may see each clashing follow-up's ID, scheduled time and owner in the refusal (R-09).
- **FR5.5** Done and Cancelled follow-ups keep their original salesperson. They are history and are never moved.

### FR6: Time

- **FR6.1** Dates and times are shown in Dhaka time (UTC+6).
- **FR6.2** "Today", "before today", "upcoming" and the weekly window (FR7.2) are judged on Dhaka calendar days, with the day starting at 00:00 Dhaka time.

### FR7: Manager numbers

- **FR7.1** For each salesperson the manager sees two counts: the number of Overdue follow-ups (FR4.1), and the number of follow-ups marked Done within the weekly window (FR7.2).
- **FR7.2** Weekly window: a seven-day window from Sunday 00:00:00 to the following Sunday 00:00:00 (exclusive), Dhaka time, that contains the current Dhaka date. Every day of the window counts, including Friday and Saturday. A Done follow-up is counted by its completion timestamp, not its scheduled date.

Example: the window for 16 December 2026 (a Wednesday) runs from Sunday 13 December 2026 00:00 to Sunday 20 December 2026 00:00 (exclusive).

### FR8: Lead history

- **FR8.1** Each lead shows its history in order. Events are: lead creation, follow-up planned, follow-up rescheduled (old and new Dhaka date and time), follow-up Done (with outcome text), follow-up Cancelled (with reason), and lead reassignment (from, to). Each entry shows the acting user and the time of the event.
- **FR8.2** History entries are append-only. They cannot be edited or deleted through the application.

## Non-functional requirements

- **NFR1 Concurrency**: the clash check (FR2.3) and the reassignment check (FR5.4) run in one transaction, backed by a database constraint so that two concurrent requests for the same owner, date and minute cannot both succeed. Test: two simultaneous requests for the same slot produce one 201 and one 409.
- **NFR2 Access control**: every route checks the user's role and ownership on the server. Passwords are stored hashed. Missing or invalid credentials return 401; a role that is not allowed returns 403; another user's record returns 404. Test: each rule in FR1 to FR5 has one request that gets the stated code.
- **NFR3 Input and errors**: every input is checked on the server. Invalid input returns 422 with the bad field names. A clash, a locked follow-up or a conflicting transfer returns 409. No crash or stack trace reaches the user. Test: each endpoint has one request with bad input that returns 422, 409 or 404 as stated.
- **NFR4 Time storage**: times are stored in UTC and converted to Dhaka time for display and for the day rules in FR6. Test: a stored value of 2026-12-18 17:30 UTC displays as 2026-12-18 23:30 Dhaka.
- **NFR5 Local run**: on a fresh clone, `docker compose up` builds and starts every service. Schema is created by migrations and seed data is loaded at first start. Root `Makefile` targets `install`, `test`, `lint` and `audit` work on a fresh clone. Test: a fresh clone runs the four targets and the stack starts with one command.
- **NFR6 Coverage**: the test command reports line coverage per part. The API is at least 80% and the web screen is at least 65%. Test: the coverage report shows both figures.
- **NFR7 Lists**: lists that can grow are paged. A list request returns at most 50 items per page by default, takes a `page` parameter, and is sorted by scheduled time. Test: with 120 items, page 1 returns 50 items, page 3 returns 20 items, and the order is the same on every request.
- **NFR8 Names and text**: names, letters and searches accept Bangla text as well as English, from saving to display. Test: a lead named with Bangla letters is saved, listed and found by a search on those letters, with the same characters returned.
- **NFR9 Screen**: labels are plain and the screen has no decorative text. Each main flow (plan a follow-up, mark Done, view Today) works with the keyboard alone and is readable at a 375 px wide viewport. Test: an end-to-end run completes each flow with keyboard input only at 375 px wide.
- **NFR10 Logs**: logs never hold passwords, tokens or personal data. Test: a log scan after the test run finds no test password or token string.
- **NFR11 Secrets**: no secret is committed. `.env.example` lists every setting with fake values. Test: a repository scan finds no `.env` file and no secret value.

## Constraints

- **C1** Assignment: one project, Project 2, with an API, a database and a simple screen.
- **C2** Local execution only. No hosted deployment and no CI pipeline in this intent.
- **C3** Git: the user makes every commit by hand. AI-DLC makes no commits and no pushes.
- **C4** Stack is not chosen yet. It is decided at the Architect stage.
- **C5** The detailed spec linked in the paper is on another machine and cannot be read. This document relies on the paper's eight requirements only.

## Assumptions

- **A1** Login identifies the user by email and password, with a role of Manager or Salesperson. One user has one role.
- **A2** Each lead has exactly one owner at any time. History records every owner change (FR8.1).
- **A3** A follow-up is a Call or a Meeting. Both have the same rules.
- **A4** Dates use Dhaka calendar days. Dhaka has no daylight saving, so UTC+6 is fixed.
- **A5** The clash rule compares date and start minute only; a follow-up has no duration.
- **A6** No weekend restriction applies to planning or views. The assignment does not mandate one. The weekly window (FR7.2) includes every day.

## Traceability to the assignment

| Paper item | Requirements |
|---|---|
| 01 Record | FR1.1, FR2.1 |
| 02 Check | FR2.2, FR2.3, FR3.4, FR5.4, NFR1 |
| 03 Flow | FR3.1, FR3.2, FR3.3 |
| 04 Find | FR4.1, FR4.2, FR4.3 |
| 05 Access | FR1.2, FR5.1, FR5.2, FR5.3, FR5.4, FR5.5 |
| 06 Time | FR2.2, FR3.4, FR6.1, FR6.2, NFR4 |
| 07 Numbers | FR7.1, FR7.2 |
| 08 History | FR8.1, FR8.2 |

## Out of scope

- Automatic assignment of leads.
- Teams.
- SMS and email notifications.
- Quotations.
- Lead notes and corrections to Done or Cancelled follow-ups.
- Hosted deployment and CI pipelines.

## Open questions

- **OQ1** Stack and tools (formatter, linter, audit): chosen at the Architect stage (C4).
- **OQ2** If the detailed spec on another machine holds rules that differ from the paper, they are reviewed once it can be read (C5).

## Compatibility sub-IDs for NFR traceability (added 2026-12-19, person approved option 3, message 8892929d)

Each approved non-functional requirement NFR1 to NFR11 has one engine-compatible sub-ID. The sub-ID is a label only: the requirement ID, wording, scope and coverage are unchanged. Every unit uses the same mapping in its NFR documents and traceability records.

| Sub-ID | Approved requirement | Name |
|---|---|---|
| NFR1.1 | NFR1 | Concurrency |
| NFR2.1 | NFR2 | Access control |
| NFR3.1 | NFR3 | Input and errors |
| NFR4.1 | NFR4 | Time storage |
| NFR5.1 | NFR5 | Local run |
| NFR6.1 | NFR6 | Coverage |
| NFR7.1 | NFR7 | Lists |
| NFR8.1 | NFR8 | Names and text |
| NFR9.1 | NFR9 | Screen |
| NFR10.1 | NFR10 | Logs |
| NFR11.1 | NFR11 | Secrets |
