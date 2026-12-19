# Functional Design Questions: U3 Follow-up planning and lifecycle

BMAD agent: Architect (Winston)
Status: answered from the approved record (requirements.md, stories.md, components.md, contract-summary.md, unit-of-work.md). The person chose Continue automatically through ordinary design checkpoints, so these were not put to them one by one. Each answer names its source; any answer the person wants changed is a Request Changes at the gate.

## Question 1: What is the clash rule?

A. The lead owner has a Planned follow-up with the same Dhaka date and start minute; Calls and Meetings alike; the start minute is compared, not a duration
B. Any overlap of durations
C. Only Calls clash
X. Other (please specify)

[Answer]: A. Same owner, same Dhaka date and start minute, Planned only. Source: FR2.3, A3, A5; AC3.3.1 to AC3.3.3.

## Question 2: How are two concurrent requests for one owner, date and minute handled?

A. Lock the owner's Planned rows in a fixed order and rely on a database unique constraint; exactly one succeeds, the other gets 409
B. Check in the application only
C. Last write wins
X. Other (please specify)

[Answer]: A. Lock order from SRS 3.9 (lead row, then Planned follow-up rows by ascending id), a partial unique index on (owner, date, minute) for Planned rows, and the application maps the unique violation to 409. Source: NFR1, AC3.3.4, AC3.8.4; contract-summary.md C9, C10.

## Question 3: How is "in the past" decided?

A. Compare Dhaka date and start minute with the current Dhaka minute; seconds are ignored; equal is refused
B. Compare in UTC
C. Allow the current minute
X. Other (please specify)

[Answer]: A. Refused when the scheduled Dhaka date and start minute are equal to or earlier than the current Dhaka minute. Source: FR2.2, A4; AC3.2.1 to AC3.2.5.

## Question 4: What may change on a Done or Cancelled follow-up?

A. Nothing: status, date, time, outcome and reason are locked; a change returns 409; a database trigger also refuses it
B. The outcome may be corrected
C. Reschedule is allowed
X. Other (please specify)

[Answer]: A. Nothing. The application returns 409 and a database trigger refuses direct changes. Source: FR3.3; AC3.6.1 to AC3.6.5.

## Question 5: What does reschedule check?

A. The new Dhaka date and minute pass FR2.2 and FR2.3, the follow-up itself is excluded from the clash check, and the old and new values go to history
B. Reschedule skips the checks
C. Reschedule creates a new follow-up
X. Other (please specify)

[Answer]: A. As stated. Source: FR3.4, R-10; AC3.7.1 to AC3.7.5.

## Question 6: What happens to Planned follow-ups when a lead is reassigned?

A. They move to the new owner in the same transaction as the lead change, unless one clashes with the receiving owner; then the whole change is refused with 409 naming every clash, and nothing moves
B. Only the lead moves; follow-ups stay with the old owner
C. Follow-ups are cancelled
X. Other (please specify)

[Answer]: A. As stated. Done and Cancelled follow-ups keep their original owner. Source: FR5.4, FR5.5; AC3.8.1 to AC3.8.5, AC3.9.1 to AC3.9.5.

## Question 7: Who may act on a follow-up?

A. Only the lead's owner (a salesperson) plans, marks Done, cancels and reschedules; a manager gets 403; another salesperson gets 404
B. A manager may act
C. Any salesperson may act
X. Other (please specify)

[Answer]: A. As stated; the check order is 401, 403, 404, then the lock, then 422 or 409. Source: FR2.1; AC3.1.4, AC3.1.5, AC3.4.4, AC3.5.4; contract-summary.md section 2.

## Question 8: What is the history for planning and lifecycle events?

A. One event through the U2 write service inside the same transaction: PLANNED, RESCHEDULED (old and new Dhaka date and time), DONE (outcome), CANCELLED (reason); a refused request writes none
B. No history for follow-ups
C. History written after the commit
X. Other (please specify)

[Answer]: A. As stated. Source: FR8.1; AC3.4.5, AC3.5.5, AC3.7.5; contract-summary.md C8.
