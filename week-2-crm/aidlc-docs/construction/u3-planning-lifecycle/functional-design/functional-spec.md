# Functional Specification: U3 Follow-up planning and lifecycle

BMAD agent: Architect (Winston)
Sources: `unit-of-work.md` (U3), `stories.md` (US3.1 to US3.9), `components.md` (FollowUps), `contract-summary.md` (C3, C7, C8, C9, sections 2 to 5), `requirements.md` (FR2.1 to FR2.3, FR3.1 to FR3.4, FR5.4, FR5.5, FR8.1, A3 to A5, NFR1, NFR4, R-09, R-10).
Source of truth here: the planning, lifecycle and reassignment workflows. Entities and rules are in `entities.md` and `rules.md`.

## 1. Scope of U3

- Stories this Unit implements: US3.1 to US3.9 (US3.8 and US3.9 are the deferred FR5.4 and FR5.5, tracked here as approved).
- Builds: the FollowUps component (plan, Done, cancel, reschedule, the clash rule with the partial unique index, the terminal lock trigger, the lock order), the atomic reassignment of Planned follow-ups (the U2 reassignment path now calls FollowUps inside its transaction), the planning, Done, cancel and reschedule screens, and the follow-up detail page.
- Does not build: the worklist views Overdue, Today and Upcoming (U4), the manager numbers and the history read (U5), the append-only triggers on the history table (U5).
- Uses from U1 and U2: sign-in and role checks (`require_role`, `require_owner`), `lock_lead` and `lock_planned` (domain_shared), the Dhaka core (`dhaka_now`, `normalize_minute`), the History write service (`write_event`), the lead read and reassignment services, paging, and the error body.

## 2. Endpoints in U3

| Endpoint | Caller | Result |
|---|---|---|
| `GET /api/leads/{lead_id}/follow-ups` | Owner of the lead, or manager | 200 page of the lead's follow-ups; 401; 404 another salesperson's lead; 422 bad `page` |
| `POST /api/leads/{lead_id}/follow-ups` | Salesperson owner | 201 planned; 401; 403 manager; 404 other salesperson; 422 bad field or past time; 409 clash |
| `POST /api/follow-ups/{id}/done` | Salesperson owner | 200 Done; 401; 403; 404; 409 not Planned; 422 outcome |
| `POST /api/follow-ups/{id}/cancel` | Salesperson owner | 200 Cancelled; 401; 403; 404; 409 not Planned; 422 reason |
| `POST /api/follow-ups/{id}/reschedule` | Salesperson owner | 200 rescheduled; 401; 403; 404; 409 not Planned or clash; 422 time in the past |

The reassignment route (`POST /api/leads/{lead_id}/reassign`, U2) gains the follow-up move and the 409 with every clash in U3; its contract is unchanged for the caller.

## 3. Workflow: plan a follow-up (US3.1, US3.2, US3.3)

1. The owner of a lead opens the lead and chooses Plan (Call or Meeting, Dhaka date, start time, note).
2. The server checks sign-in (401), then role (403 for a manager, BR3.1), then the lead ownership (404 for another salesperson).
3. The server checks each field (BR3.2): 422 naming each bad field.
4. The server converts the Dhaka date and start time to the UTC minute and checks the time is after the current Dhaka minute (BR3.3). IF not THEN 422 naming `scheduled_at`.
5. IN ONE transaction: lock the lead row (`lock_lead`), lock the owner's Planned rows by ascending id (`lock_planned`), check the clash (BR3.4), insert the follow-up as PLANNED, and write PLANNED to history (BR3.15). The partial unique index is the final guard (BR3.5); its violation is answered as 409.
6. IF a clash THEN 409 naming the caller's own conflicting follow-up (ID and Dhaka time) and nothing is saved (BR3.6).
7. The server returns 201 with the follow-up.

## 4. Workflow: mark Done or cancel (US3.4, US3.5, US3.6)

1. The owner opens a Planned follow-up and chooses Done (with an outcome) or Cancel (with a reason).
2. The server checks sign-in (401), role (403 for a manager), and ownership (404).
3. Lock the lead row and the follow-up row, then re-read the status under the lock. IF the follow-up is not PLANNED THEN 409 and nothing changes (BR3.10).
4. IF the outcome (or reason) is blank or longer than 1000 THEN 422 naming it (BR3.7, BR3.8).
5. IN ONE transaction: lock the lead row, lock the follow-up row, set status DONE (or CANCELLED), store the outcome (or reason) and `completed_at` (UTC), and write DONE (or CANCELLED) to history with the outcome (or reason) and the actor (BR3.15).
6. The server returns 200. A Done or Cancelled follow-up offers no correction control (BR3.11).

## 5. Workflow: reschedule a follow-up (US3.7)

1. The owner opens a Planned follow-up and chooses a new Dhaka date and start time.
2. The server checks sign-in, role, ownership (401, 403, 404) and that the follow-up is PLANNED (409 otherwise).
3. The new time must pass BR3.3: IF not THEN 422 naming `scheduled_at`. This applies to an Overdue follow-up too (R-10).
4. IN ONE transaction: lock the lead row and the owner's Planned rows by ascending id; check for another PLANNED follow-up of the owner at the new minute, excluding this one (BR3.9); IF one exists THEN 409 naming it; ELSE store the new `scheduled_at` and write RESCHEDULED with the old and new Dhaka date and time (BR3.15).
5. The server returns 200.

## 6. Workflow: reassign a lead with its Planned follow-ups (US3.8, US3.9)

1. A manager reassigns a lead (U2 workflow, steps 1 to 4 unchanged).
2. IN ONE transaction, after the U2 lock and owner checks: lock the lead row (already held), then lock the moving PLANNED rows and the receiving owner's PLANNED rows together by ascending id (`lock_planned`, SRS 3.9 order).
3. Find every moving PLANNED row that clashes (BR3.4) with a PLANNED row of the receiving owner.
4. IF any clash THEN 409 naming every clashing follow-up (ID, Dhaka time and owner); nothing changes, no event is written (BR3.12, AC3.8.2, AC3.8.3, AC3.8.5).
5. ELSE set owner_id of every PLANNED row of the lead to the receiving owner, change the lead owner, and write REASSIGNED (BR3.12, BR3.13).
6. DONE and CANCELLED rows keep their owner (BR3.13). A follow-up later completed is recorded under the owner at completion (BR3.14).
7. Two concurrent reassignments that would clash: one succeeds, the other gets 409 (BR3.5, AC3.8.4).

## 7. Lifecycle state machine

```mermaid
stateDiagram-v2
    [*] --> PLANNED: plan (salesperson owner)
    PLANNED --> PLANNED: reschedule to a valid, unclashing time
    PLANNED --> DONE: mark Done with outcome
    PLANNED --> CANCELLED: cancel with reason
    DONE --> [*]
    CANCELLED --> [*]
```

Text fallback: a follow-up starts PLANNED. Reschedule keeps it PLANNED. Done and Cancelled are terminal: every change to them returns 409. A reassignment moves only PLANNED follow-ups.

## 8. Screens (375 px, keyboard use)

- Plan dialog on a lead (salesperson owner only): kind, Dhaka date, start time, note; field errors beside each field; a 409 names the conflicting follow-up.
- Done form and Cancel form on a Planned follow-up: outcome or reason, with a field error.
- Reschedule form on a Planned follow-up: new date and start time.
- Follow-up detail: kind, Dhaka time, status, note, owner name, outcome or reason and completion time for a terminal follow-up; no correction control on Done or Cancelled (BR3.11).
- Every screen works with the keyboard and at 375 px (US1.5).

## 9. Error handling and corners

- Concurrent plan or reschedule for the same slot: one 201 or 200, one 409 (BR3.5).
- A time in UTC that is in the future in Dhaka is accepted (AC3.2.5).
- Reschedule to the same time on the same date is not refused as a clash with itself (AC3.7.3).
- A failed write rolls back the change and its event together.
- The 1000-character limit on note, outcome and reason is taken from the contract schema (C3, maxLength 1000).
- Logs never hold a note, outcome, reason or personal data (US1.6).

## 10. Derived views

Entity relationship (derived from `entities.md`):

```mermaid
erDiagram
    LEAD ||--o{ FOLLOW_UP : has
    APP_USER ||--o{ FOLLOW_UP : owns
    LEAD ||--o{ LEAD_EVENT : records
    FOLLOW_UP {
        int id
        int lead_id
        int owner_id
        enum kind
        enum status
        timestamp scheduled_at
        text note
        text outcome
        text reason
        timestamp completed_at
    }
```

Text fallback: a lead has many follow-ups; each follow-up has one owner (a salesperson) and one lead.

Rules summary (derived from `rules.md`): BR3.1 to BR3.16 as listed there.
