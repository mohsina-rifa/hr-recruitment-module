# Requirements Analysis Questions

> Answer mode: Chat. The person gave every answer in chat on 2026-12-18 (prompt 13), as
> accepted business decisions. Each `[Answer]` line records that decision. Answers
> marked "Clarified" add the person's extra conditions.

## Question 1: Scheduling clash

What counts as a scheduling clash between two follow-ups?

A. Same salesperson, same Dhaka date and same start minute (Recommended)
B. Overlapping time windows, with a fixed duration per call
X. Other (please specify)

[Answer]: A. Same salesperson, same Dhaka date and same start minute. Clarified: applies to both calls and meetings, including concurrent requests (the check must hold when two requests arrive together).

## Question 2: Which follow-ups block a slot

Do Done or Cancelled follow-ups block a time slot?

A. No, only Planned follow-ups block a slot (Recommended)
B. Yes, every follow-up blocks its slot
X. Other (please specify)

[Answer]: A. No, only Planned follow-ups block a slot.

## Question 3: Past times

When is a follow-up "in the past"?

A. Earlier than the current Dhaka time when it is saved (Recommended)
B. Earlier than the start of the current Dhaka day
X. Other (please specify)

[Answer]: A. Earlier than the current Dhaka time when it is saved.

## Question 4: Overdue, Today and Upcoming

How are the three views split?

A. Overdue: Planned with an earlier date. Today: Planned with today's date at any hour. Upcoming: Planned with a later date (Recommended)
B. Overdue: Planned and past its time. Today: Planned and not yet past its time
X. Other (please specify)

[Answer]: A. Overdue: Planned with an earlier Dhaka date. Today: Planned with today's Dhaka date at any hour. Upcoming: Planned with a later date.

## Question 5: Reassignment with a clash

What happens when a lead's open follow-ups would clash with the receiving salesperson's schedule?

A. Reject the entire reassignment with no partial change; the refusal names the clashing follow-up (Recommended)
B. Move the non-clashing follow-ups and leave the rest with the old salesperson
X. Other (please specify)

[Answer]: A. Reject the entire reassignment with no partial change; the refusal names the clashing follow-up. Clarified: this is atomic.

## Question 6: Which follow-ups move on reassignment

A. Only Planned follow-ups move; Done and Cancelled keep their original salesperson (Recommended)
B. All follow-ups move
X. Other (please specify)

[Answer]: A. Only Planned follow-ups move. Clarified: Done and Cancelled follow-ups keep their historical owner.

## Question 7: Terminal statuses

A. Done and Cancelled are locked; Done needs a non-empty outcome and Cancelled a non-empty reason (Recommended)
B. Done and Cancelled can be edited within 24 hours
X. Other (please specify)

[Answer]: A. Done and Cancelled are locked; Done needs an outcome and Cancelled needs a reason. Revision 2 (Request Changes): lead notes and corrections are removed; unsupported functionality is not added.

## Question 8: Rescheduling

A. A Planned follow-up can be moved to a new date and time; the same past and clash checks apply; history keeps the old and new values (Recommended)
B. Rescheduling is not allowed; cancel and create a new follow-up instead
X. Other (please specify)

[Answer]: A. Rescheduling is allowed with the same checks; history keeps the old and new values.

## Question 9: Time storage and display

A. Store UTC; show Dhaka time (fixed UTC+6); day boundaries at Dhaka midnight (Recommended)
X. Other (please specify)

[Answer]: A. Store UTC; show Dhaka time (UTC+6); day boundaries at Dhaka midnight.

## Question 10: Weekly statistics

What does "this week" mean for the done count?

A. A seven-day window, Sunday 00:00 to the next Sunday 00:00 Dhaka time, counted by actual completion timestamp; every day counts (Recommended)
B. Monday to Sunday, by actual completion timestamp
C. Monday to Sunday, by scheduled date
X. Other (please specify)

[Answer]: A. Seven-day window, Sunday 00:00 to next Sunday 00:00 (exclusive), Dhaka time, by actual completion timestamp; weekend completions are included. Revision 2 (Request Changes).

## Question 11: Audit history

A. Append-only history per lead: creation, reschedules (old and new), Done or Cancelled with its text, reassignments (from, to, by whom), each with time and actor (Recommended)
X. Other (please specify)

[Answer]: A. Append-only history per lead with the events listed.

## Question 12: Calls and meetings

A. One record with a type field (Call or Meeting); both follow identical rules (Recommended)
B. Calls only; meetings are out of scope
X. Other (please specify)

[Answer]: A. One record with a type field (Call or Meeting).

## Question 13: Lead creation

Who may create leads?

A. Managers create and assign leads; salespeople cannot create leads (Recommended)
B. Salespeople create leads for themselves; managers assign
X. Other (please specify)

[Answer]: A. Managers create and assign leads.

## Question 14: Identification of the manager

A. Email and password login with a role of Manager or Salesperson; the manager role sees all leads (Recommended)
X. Other (please specify)

[Answer]: A. Email and password login with a role of Manager or Salesperson.

## Question 15: Weekend scheduling

Can a follow-up be planned on a Friday or Saturday?

A. Yes, any day; no weekend restriction, because the assignment does not mandate one (Recommended)
B. No; weekend dates are refused
X. Other (please specify)

[Answer]: A. Yes, any day. Revision 2 (Request Changes): weekend restrictions apply only where the assignment mandates them, and it does not; recorded as assumption A6.

## Question 16: Revision 2 clarifications (Request Changes)

Which clarifications from the Request Changes should the requirements follow?

A. Apply all of them as written in requirements.md revision 2 (Recommended)
X. Other (please specify)

[Answer]: A. Apply all of them as written in requirements.md revision 2: manager views and creates, assigns and reassigns leads but does not manage follow-ups; the clash check uses the lead owner's schedule whatever the acting user; a time equal to the current Dhaka minute is refused; reassignment is atomic; NFR tests are stated; the paper-to-requirement table is included.
