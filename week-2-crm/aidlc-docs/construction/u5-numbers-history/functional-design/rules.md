# Business Rules: U5 Manager numbers and lead history

BMAD agent: Architect (Winston)
Sources: `stories.md` (US5.1 to US5.4, AC4.3.5), `unit-of-work.md` (U5), `functional-design-questions.md` (answers 1 to 14), U3 `rules.md` (BR3.10, BR3.14, BR3.15), U4 `rules.md` (BR4.2, BR4.10).

## Rules

| ID | Rule | Source |
|---|---|---|
| BR5.1 | The team page and team API are for managers only. A salesperson gets 403; no sign-in gets 401. | AC5.1.3 |
| BR5.2 | The team list is every account with the salesperson role, ordered by id, paged 50 per page; `page` below 1 or not a number gives 422 naming `page`. | NFR7; AC5.1.2 |
| BR5.3 | A salesperson's Overdue count is the number of their PLANNED follow-ups whose Dhaka date is before the current Dhaka date. Done and Cancelled rows never count. Zero when none. | AC5.1.1, AC5.1.2, AC5.1.4; BR4.2 |
| BR5.4 | The Done window is [most recent Sunday 00:00 Dhaka, following Sunday 00:00 Dhaka), half-open, converted to UTC for the filter. Every day counts. | AC5.2.1 to AC5.2.4 |
| BR5.5 | A salesperson's weekly Done count is the number of their DONE follow-ups whose `completed_at` falls in the window. The window is decided by completion time, not planned time. | AC5.2.2, AC5.2.3, AC5.2.5 |
| BR5.6 | Overdue and Done counts are computed on each read and stored nowhere. | AC5.1.1 |
| BR5.7 | A manager reads any lead's history. A salesperson reads only their own lead's history; another salesperson's lead gives 404. The check order is 401, 403 (none in this route), 404, then 422 for `page`; a lead id that does not exist gives the same 404 | AC5.3.5 |
| BR5.8 | History entries are ordered by `occurred_at`, then `id`, and paged 50 per page. | AC5.3.1 |
| BR5.9 | Each entry shows the actor's name, the time in Dhaka time labelled "Dhaka time", and the event's own facts: from and to owner for REASSIGNED; kind and time for PLANNED; from and to time for RESCHEDULED; outcome or reason for DONE and CANCELLED; owner for CREATED. | AC5.3.2, AC5.3.3, AC5.3.4, AC4.3.5 |
| BR5.10 | The application has no edit or delete route for history. PUT, PATCH and DELETE on an entry return 405. | AC5.4.1, AC5.4.2 |
| BR5.11 | A database trigger on the lead_event table refuses UPDATE and DELETE, with an error, for each row; a TRUNCATE on the table is refused by a statement-level trigger. | AC5.4.3, AC5.4.4 |
| BR5.12 | The follow_up trigger refuses any change to `lead_id` on every row (a follow-up never moves to another lead), and any change to `completed_at` on DONE and CANCELLED rows (correction from the U3 review). | BR3.10; correction |
| BR5.13 | The read of `lead_id` in `_lock_and_read` is safe without a lock because BR5.12 makes `lead_id` immutable on every row after insert. The code comment says so (correction from the U3 review). | correction |
| BR5.14 | Every action writes exactly one history event in the same transaction as the action; no earlier entry changes. | AC5.4.5; BR3.15 |

## Out of scope for U5

- New features beyond the stories. Notes, SMS, email, quotations, teams, automatic assignment (out of scope in the brief).
