# Business Rules: U4 Worklist and time

BMAD agent: Architect (Winston)
Sources: `stories.md` (US4.1 to US4.4), `unit-of-work.md` (U4), `functional-design-questions.md` (answers 1 to 10), U3 `rules.md` (BR3.2, BR3.3, BR3.16).

## Rules

| ID | Rule | Source |
|---|---|---|
| BR4.1 | The worklist lists only PLANNED follow-ups whose lead is owned by the signed-in salesperson. Done, Cancelled and other salespeople's rows never appear. | AC4.1.1, AC4.1.2, AC4.1.3 |
| BR4.2 | A follow-up's group is decided by its Dhaka date against the current Dhaka date: before it is Overdue; equal is Today; after it is Upcoming. | AC4.1.1, AC4.2.1, AC4.2.2, AC4.2.3 |
| BR4.3 | The current Dhaka date is read on every request. No cached date is used. | AC4.2.4 |
| BR4.4 | Weekend days have no special rule. | AC4.2.5 |
| BR4.5 | Each group is sorted by `scheduled_at` ascending, then `id` ascending. The order is the same on every request. | AC4.4.3 |
| BR4.6 | The page size is 50 for each list. `page` defaults to 1; `page` below 1 or not an integer returns 422 naming `page`; a page past the last returns an empty list. | AC4.4.1, AC4.4.2, AC4.4.4, AC4.4.5 |
| BR4.7 | A salesperson's request for another salesperson's worklist is not possible: the list is always the caller's own. A manager gets 403. | AC4.1.3; questions answer 5 |
| BR4.8 | An Overdue, Today or Upcoming row offers Done, Cancel and Reschedule. They call the U3 services unchanged. | AC4.1.5 |
| BR4.9 | A reschedule from the worklist must give a time in the future at the minute (BR3.3). | AC4.1.5 |
| BR4.10 | Every time shown is converted to Dhaka time and labelled "Dhaka time". Stored values stay in UTC. | AC4.3.1 to AC4.3.4 |
| BR4.11 | Opening the worklist writes nothing and records no history event. | questions answer 10 |
| BR4.12 | Overdue, Today and Upcoming show a plain text message when the group is empty. | AC4.1.4 |

## Out of scope for U4

- Manager team views and counts: U5 (BR5.x).
- History read and its Dhaka times: U5 (AC4.3.5 is built there, using the display helper added here).
