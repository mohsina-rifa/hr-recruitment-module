# CRM Project 2, Sales Follow-ups: Personas

BMAD agent: UX Expert (Sally)
Status: version 1.0, approved by the user (2026-12-19). Roles stay as Salesperson and Sales Manager (no named individuals). Based only on the approved PRD (version 1.1) and SRS (version 1.1). Every goal, responsibility, pain point and journey step maps to an existing requirement ID from `requirements.md`. No new requirement is introduced. The epics follow after approval.

## Change Log

| Date | Version | Description | Author |
|---|---|---|---|
| 2026-12-19 | 1.0 | Approved by the user; roles kept role-based (Salesperson, Sales Manager). | UX Expert (Sally) |
| 2026-12-19 | 1.0 | First draft of two personas (Salesperson, Sales Manager), usability goals and design principles. Mapped to FR, NFR and BR IDs only. | UX Expert (Sally) |

## 1. Target User Personas

Two roles exist (PRD section 3, SRS section 2.1). Each user has exactly one role (A1).

### 1.1 Persona: Salesperson

- **Name used in this document:** Salesperson (role persona, no individual named)
- **Role:** Sales staff at Acme Tees who own a set of leads and promise customers calls and meetings.
- **Access:** Own leads and own follow-ups only (FR5.1, NFR2).

**Goals**

- Know which customer to call today and which follow-ups are late (FR4.1, FR4.2).
- Record the result of each call or meeting, or cancel it with a reason (FR3.1, FR3.2).
- Move a planned follow-up to a new time without losing the earlier record (FR3.4, FR8.1).
- See the full history of a lead before calling (FR8.1).

**Responsibilities in the system**

- Plans Call and Meeting follow-ups on own leads, with a date, start time and note (FR2.1).
- Marks follow-ups Done with an outcome, or Cancelled with a reason (FR3.1, FR3.2).
- Reschedules Planned follow-ups; an Overdue follow-up moves only to a future time (FR3.4, R-10).
- Views the worklist with Overdue, Today and Upcoming follow-ups (FR4.1, FR4.2, FR4.3).

**Pain points (from the PRD and BRD)**

- Forgets planned calls and meetings (PRD section 2; BRD G1).
- Cannot tell which late follow-ups are still open (FR4.1).
- Could book two follow-ups at the same time without being told (FR2.3, BR3).
- Loses the history of a call when it is rescheduled (FR3.4, FR8.1).

**Limits**

- Cannot create leads (FR1.2, returns 403).
- Cannot see another salesperson's leads (FR5.1, returns 404).
- Cannot change Done or Cancelled follow-ups (FR3.3, returns 409).

**User journey: follow up on a lead**

| Step | What the Salesperson does | Requirement IDs |
|---|---|---|
| 1 | Logs in and opens the worklist | NFR2 |
| 2 | Reads Overdue and Today, sorted by scheduled time and paged | FR4.1, FR4.2, NFR7 |
| 3 | Opens a lead and reads its history | FR8.1 |
| 4 | Plans a new Call or Meeting; a past time or a clash is refused with a clear message | FR2.1, FR2.2, FR2.3, NFR3 |
| 5 | After the call, marks the follow-up Done with an outcome | FR3.1 |
| 6 | If the customer cannot be reached, cancels with a reason or reschedules to a future time | FR3.2, FR3.4 |

**Journey: Dhaka time**

- Every time shown is in Dhaka time, so "today" means the Dhaka calendar day (FR6.1, FR6.2, NFR4).

### 1.2 Persona: Sales Manager

- **Name used in this document:** Sales Manager (role persona, no individual named)
- **Role:** Manages the sales team, keeps the lead book, and checks whether each salesperson is keeping up.
- **Access:** All leads and follow-ups, team numbers, lead creation, assignment and reassignment (FR5.2, FR7.1, FR1.1).

**Goals**

- See each salesperson's late follow-ups and recent Done count at a glance (FR7.1, FR7.2).
- Create a lead and assign it to one salesperson (FR1.1).
- Move a lead to another salesperson without losing its planned calls (FR5.3, FR5.4).
- Check the history of any lead (FR8.1).

**Responsibilities in the system**

- Creates leads and assigns each one to exactly one salesperson (FR1.1).
- Reassigns leads; Planned follow-ups move with the lead, or the change is refused in full (FR5.3, FR5.4).
- Reads the team page with per-salesperson Overdue and Done-this-week counts (FR7.1, FR7.2).
- Does not plan, complete, cancel or reschedule follow-ups (SRS 2.1, FR5.3).

**Pain points (from the PRD and BRD)**

- Cannot see which salesperson is behind (PRD section 2; BRD G2).
- A reassignment could silently drop planned calls (FR5.4, BR6).
- A refused reassignment must say which follow-up clashes and who owns it (FR5.4, R-09).
- Cannot tell when a lead's ownership or follow-ups changed (FR8.1, BR10).

**Limits**

- Cannot plan, complete, cancel or reschedule follow-ups; these requests return 403 (FR2.1, FR5.2).
- Cannot create leads for the sales team by any other route; the create action is manager-only (FR1.2).

**User journey: reassign a lead**

| Step | What the Sales Manager does | Requirement IDs |
|---|---|---|
| 1 | Logs in and opens the team page | FR7.1, NFR2 |
| 2 | Opens a lead from the lead list (all leads are visible) | FR5.2 |
| 3 | Chooses another salesperson as the new owner | FR5.3 |
| 4 | If a Planned follow-up clashes, reads the refusal: the clashing follow-up's ID, time and owner | FR5.4, R-09 |
| 5 | Retries after resolving the clash; Done and Cancelled follow-ups stay with the original owner | FR5.5 |
| 6 | Opens the lead history to confirm the change is recorded | FR8.1, FR8.2 |

**User journey: check the team**

| Step | What the Sales Manager does | Requirement IDs |
|---|---|---|
| 1 | Opens the team page | FR7.1 |
| 2 | Reads each salesperson's Overdue count | FR4.1, FR7.1 |
| 3 | Reads each salesperson's Done count for the current Sunday-to-Sunday window | FR7.2, BR9 |

## 2. Usability Goals

Each goal names the requirement that proves it. No goal sets a new number; the numbers come from the approved requirements.

| Goal | What success looks like | Requirement IDs |
|---|---|---|
| Ease of learning | Both roles see only the screens they use, with plain labels | NFR9, FR5.1, FR5.2 |
| Efficiency of use | Plan, Done and worklist flows work with the keyboard alone | NFR9 |
| Error prevention | Clashes, past times, locked records and invalid input are refused before any change is saved, with a message naming the field or follow-up | FR2.2, FR2.3, FR3.3, NFR3 |
| Clear feedback | Every refusal names the bad field (422) or the conflicting follow-up (409); no stack trace is shown | NFR3, FR5.4 |
| Readability on a phone-sized screen | All main flows are readable at 375 px wide | NFR9 |
| Language | Bangla and English names and notes display unchanged | NFR8 |
| Time clarity | Every time is shown in Dhaka time | FR6.1, NFR4 |
| Return to a lead without relearning | The lead page shows follow-ups and history in one place | FR8.1, FR2.1 |

Accessibility beyond NFR9 (a WCAG level) is not set in the approved requirements. It stays open as OQ3 in the PRD.

## 3. Core Design Principles

1. **Clarity over cleverness.** Labels and messages say what happened and what to do next. Source: NFR9, NFR3.
2. **Show only what is needed.** The salesperson sees only own leads; the manager sees all leads and the team numbers. Source: FR5.1, FR5.2, SRS section 6.2.
3. **Consistent patterns.** Overdue, Today and Upcoming use the same list layout, sorting and paging. Source: FR4.1, FR4.2, FR4.3, NFR7.
4. **Immediate, specific feedback.** A refused action names the field (422), the conflicting follow-up (409) or the locked record (409). Source: NFR3, FR2.3, FR3.3, FR5.4.
5. **Accessible by default.** Keyboard use and a 375 px layout are built in from the first screen, not added later. Source: NFR9, NFR8.

## 4. Traceability Summary

| Persona | Requirement IDs used |
|---|---|
| Salesperson | FR2.1, FR2.2, FR2.3, FR3.1, FR3.2, FR3.3, FR3.4, FR4.1, FR4.2, FR4.3, FR5.1, FR6.1, FR6.2, FR8.1, NFR2, NFR3, NFR4, NFR7, NFR8, NFR9, R-10 |
| Sales Manager | FR1.1, FR1.2, FR4.1, FR5.2, FR5.3, FR5.4, FR5.5, FR7.1, FR7.2, FR8.1, FR8.2, NFR2, NFR3, BR6, BR9, R-09 |

No requirement ID appears here that is absent from `requirements.md`. No new requirement is introduced by this document.

## 5. Open Items

- OQ2: the detailed design specification is on another machine and has not been reviewed. Personas may need a change when it is received.
- OQ3: WCAG level not set (see section 2).
