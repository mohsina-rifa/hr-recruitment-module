# Business Rules: U3 Follow-up planning and lifecycle

BMAD agent: Architect (Winston)
Sources: `requirements.md` (FR2.1 to FR2.3, FR3.1 to FR3.4, FR5.4, FR5.5, FR8.1, A3 to A5, NFR1, NFR4, R-09, R-10), `stories.md` (US3.1 to US3.9), `contract-summary.md` (sections 2, 3, C3, C7, C8, C9).

## Source of truth

```yaml
rules:
  - id: BR3.1
    statement: Only the lead's owner, a salesperson, plans a follow-up on the lead.
    category: authorization
    applies_to: Plan follow-up
    trigger: Request to plan a follow-up
    logic: After sign-in (401) and role (403: a manager is refused), IF the lead is not the caller's THEN 404.
    violation_behaviour: 403 for a manager; 404 for another salesperson's lead.
    source: FR2.1; AC3.1.4, AC3.1.5
  - id: BR3.2
    statement: A follow-up needs a kind, a Dhaka date, a start time and a non-empty note.
    category: validation
    applies_to: Plan follow-up fields kind, scheduled_date, start_time, note
    trigger: Plan follow-up
    logic: IF kind is not CALL or MEETING, or a date or time is missing or not valid, or the note is blank or longer than 1000 THEN refuse.
    violation_behaviour: 422 naming each bad field (note for an empty note, AC3.1.3).
    source: FR2.1, A3; AC3.1.1 to AC3.1.3
  - id: BR3.3
    statement: A follow-up at or before the current Dhaka minute is refused.
    category: validation
    applies_to: Plan follow-up; reschedule to a new time
    trigger: Plan or reschedule
    logic: The new time is taken in Dhaka: seconds are ignored. IF the scheduled Dhaka date and start minute are equal to or earlier than the current Dhaka minute THEN refuse; ELSE accept. A time in UTC is converted to Dhaka before this check.
    violation_behaviour: 422 naming scheduled_at; nothing is saved.
    source: FR2.2, A4; AC3.2.1 to AC3.2.5
  - id: BR3.4
    statement: Two Planned follow-ups of one owner cannot share a Dhaka date and start minute, whatever their kind.
    category: constraint
    applies_to: FollowUp (owner_id, Dhaka date, Dhaka minute) for status PLANNED
    trigger: Plan, reschedule, or a reassignment that moves follow-ups
    logic: IF a PLANNED follow-up of the owner already has the same Dhaka date and minute THEN refuse with 409 naming that follow-up. The moving follow-up itself is excluded when rescheduling (BR3.9). Calls and Meetings clash alike; a start minute of 14:00 and 14:01 do not clash.
    violation_behaviour: 409 naming the existing follow-up (ID and time); nothing is saved.
    source: FR2.3, A3, A5; AC3.3.1 to AC3.3.3
  - id: BR3.5
    statement: Concurrent requests for the same owner, date and minute give one success and one 409.
    category: constraint
    applies_to: Plan, reschedule and reassignment
    trigger: Two requests that would create the same Planned slot at the same time
    logic: The lead row is locked first (lock_lead), then the owner's Planned rows are locked in ascending id order (lock_planned); the partial unique index on Planned (owner_id, Dhaka date, Dhaka minute) is the final guard, and its violation is answered as 409.
    violation_behaviour: The second request gets 409; never two Planned rows in one slot.
    note: The 1000-character limit on note, outcome and reason is a team-set bound adopted from U1 text limits (contract C3 schema maxLength 1000); it is stated in contract-summary.md section 3, not invented here.
    source: NFR1; AC3.3.4, AC3.8.4; contract-summary.md C9 and SRS 3.9 lock order
  - id: BR3.6
    statement: A 409 for a clash names only the caller's own conflicting follow-up when the caller is a salesperson planning or rescheduling.
    category: policy
    applies_to: Clash responses for plan and reschedule
    trigger: A clash refusal
    logic: The body names the conflicting follow-up's ID and its Dhaka time only. A manager's reassignment refusal names owner too (BR3.12).
    violation_behaviour: Not applicable; this is the response shape.
    source: AC3.3.5; FR2.3
  - id: BR3.7
    statement: Marking Done needs a Planned follow-up and a non-empty outcome; only the owner may mark it.
    category: validation
    applies_to: Mark Done
    trigger: Request to mark Done
    logic: After sign-in (401), role (403 for a manager), ownership (404), lock the lead row and the follow-up row, re-read the status under the lock: IF status is not PLANNED THEN 409 (BR3.10); IF outcome is blank or longer than 1000 THEN 422 naming outcome; ELSE set status DONE, outcome, completed_at now (UTC).
    violation_behaviour: 422 naming outcome; no change.
    source: FR3.1; AC3.4.1 to AC3.4.4
  - id: BR3.8
    statement: Cancelling needs a Planned follow-up and a non-empty reason; only the owner may cancel it.
    category: validation
    applies_to: Cancel
    trigger: Request to cancel
    logic: After sign-in (401), role (403 for a manager), ownership (404), lock the lead row and the follow-up row, re-read the status under the lock: IF status is not PLANNED THEN 409 (BR3.10); IF reason is blank or longer than 1000 THEN 422 naming reason; ELSE set status CANCELLED, reason, completed_at now (UTC).
    violation_behaviour: 422 naming reason; no change.
    source: FR3.2; AC3.5.1, AC3.5.2, AC3.5.4
  - id: BR3.9
    statement: Rescheduling moves a Planned follow-up to a new Dhaka date and start time that passes BR3.3 and BR3.4; the follow-up is not refused as a clash with itself.
    category: constraint
    applies_to: Reschedule
    trigger: Request to reschedule
    logic: After sign-in, role, ownership, lock the lead row and the owner's PLANNED rows (ascending id), re-read the status under the lock: IF status is not PLANNED THEN 409 (BR3.10); IF the new time fails BR3.3 THEN 422 naming scheduled_at; IF another PLANNED follow-up of the owner has the new minute THEN 409 naming it; ELSE store the new scheduled_at and write RESCHEDULED with old and new Dhaka date and time.
    violation_behaviour: 422 or 409; nothing changes, no event is written.
    source: FR3.4, FR2.2, FR2.3, R-10; AC3.7.1 to AC3.7.5
  - id: BR3.10
    statement: A Done or Cancelled follow-up is locked: any change returns 409 and nothing changes.
    category: constraint
    applies_to: Mark Done, cancel, reschedule and any edit of a terminal follow-up
    trigger: Any request to change a DONE or CANCELLED follow-up
    logic: The status is read again under the row lock, never before it; IF status is DONE or CANCELLED THEN refuse with 409. The database also refuses an update of status, scheduled_at, note, outcome, reason or owner_id on a terminal row.
    violation_behaviour: 409 through the application; the database trigger refuses direct changes.
    source: FR3.3; AC3.6.1 to AC3.6.5
  - id: BR3.11
    statement: No correction action exists for a Done or Cancelled follow-up.
    category: policy
    applies_to: Follow-up screens and API
    trigger: Viewing a terminal follow-up
    logic: No correct, undo or edit control is shown or offered for DONE or CANCELLED.
    violation_behaviour: Not applicable.
    source: FR3.3; AC3.6.5
  - id: BR3.12
    statement: On reassignment the Planned follow-ups of the lead move to the receiving salesperson in the same transaction, or the whole change is refused.
    category: constraint
    applies_to: Reassign lead (extends U2 BR2.10)
    trigger: A valid reassignment
    logic: After the lead row lock (lock_lead) and the owner checks of U2, lock the moving PLANNED rows and the receiving owner's PLANNED rows together by ascending id (lock_planned, the SRS 3.9 order). IF any moving row clashes (BR3.4) with a PLANNED row of the receiving owner THEN refuse with 409 naming every clash (ID, Dhaka time and owner); nothing changes. ELSE move every PLANNED row of the lead to the receiving owner, change the lead owner, and write REASSIGNED.
    violation_behaviour: 409 with the full list of clashes; no owner change, no follow-up move, no event.
    source: FR5.4, NFR1, R-09; AC3.8.1 to AC3.8.3, AC3.8.5
  - id: BR3.13
    statement: Done and Cancelled follow-ups keep their original owner on reassignment.
    category: constraint
    applies_to: Reassign lead
    trigger: A valid reassignment
    logic: Only PLANNED rows of the lead change owner_id; DONE and CANCELLED rows are not touched.
    violation_behaviour: Not applicable.
    source: FR5.5; AC3.9.1 to AC3.9.4
  - id: BR3.14
    statement: A follow-up completed after a move is recorded under the owner at completion.
    category: policy
    applies_to: Mark Done and cancel after reassignment
    trigger: A Planned follow-up that moved to a new owner is later completed
    logic: The completing salesperson is the owner at that time; owner_id is the new owner, and the Done or Cancelled row keeps it from then on.
    violation_behaviour: Not applicable.
    source: AC3.9.5
  - id: BR3.15
    statement: Every planning, rescheduling, Done and cancel action writes one history event, in the same transaction as the change.
    category: policy
    applies_to: Plan, reschedule, Done, cancel; LeadEvent through the U2 write service
    trigger: A successful action
    logic: IN ONE transaction save the change and write PLANNED, RESCHEDULED (old and new Dhaka date and time), DONE (outcome) or CANCELLED (reason), with the actor and the time. A refused request writes no event.
    violation_behaviour: The whole request fails; neither the change nor the event remains.
    source: FR8.1; AC3.4.5, AC3.5.5, AC3.7.5, AC3.8.5
  - id: BR3.16
    statement: Times are stored in UTC to the minute and shown in Dhaka time (UTC+6); seconds are ignored.
    category: calculation
    applies_to: scheduled_at, completed_at, every displayed time
    trigger: Store or display a time
    logic: Store the UTC minute (seconds set to zero). The Dhaka date is the UTC date plus six hours; the Dhaka minute is the UTC minute of day plus six hours.
    violation_behaviour: Not applicable.
    source: NFR4; A4; FR6.1
```

## Rules summary

| Rule | Category | Short statement | Source |
|---|---|---|---|
| BR3.1 | authorization | Only the lead's owner plans; manager 403; other salesperson 404 | FR2.1 |
| BR3.2 | validation | Kind, date, time and a non-empty note | FR2.1 |
| BR3.3 | validation | Not at or before the current Dhaka minute (422 scheduled_at) | FR2.2 |
| BR3.4 | constraint | One Planned follow-up per owner, Dhaka date and minute (409) | FR2.3 |
| BR3.5 | constraint | Concurrent requests: one succeeds, one 409 (lock order, unique index) | NFR1 |
| BR3.6 | policy | Clash names the caller's own conflicting follow-up | AC3.3.5 |
| BR3.7 | validation | Done needs a Planned follow-up and an outcome | FR3.1 |
| BR3.8 | validation | Cancel needs a Planned follow-up and a reason | FR3.2 |
| BR3.9 | constraint | Reschedule passes the time rules; not a clash with itself | FR3.4, R-10 |
| BR3.10 | constraint | Done and Cancelled are locked (409; database trigger); status re-read under the lock | FR3.3 |
| BR3.11 | policy | No correction control on terminal follow-ups | FR3.3 |
| BR3.12 | constraint | Reassignment locks both owners' Planned rows, moves them or refuses with every clash listed | FR5.4, R-09, NFR1 |
| BR3.13 | constraint | Done and Cancelled keep their owner | FR5.5 |
| BR3.14 | policy | Completion after a move is under the owner at completion | AC3.9.5 |
| BR3.15 | policy | One history event per action, same transaction | FR8.1 |
| BR3.16 | calculation | UTC storage, Dhaka display, seconds ignored | NFR4, A4 |
