# Functional Design Questions: U4 Worklist and time

BMAD agent: Architect (Winston)
Sources: `stories.md` (US4.1 to US4.4), `unit-of-work.md` (U4), `rules.md` (U3 BR3.16, Dhaka time), `entities.md` (U3 FollowUp), `functional-spec.md` (U3).

These questions were answered from the record. Each answer states the choice made and where it comes from. The person can change any of them at the review.

1. Which follow-ups does the worklist show?
   Answer: only the signed-in salesperson's own PLANNED follow-ups (AC4.1.1, AC4.1.3). Done and Cancelled rows never appear (AC4.1.2).

2. How is a follow-up placed in Overdue, Today or Upcoming?
   Answer: by its Dhaka calendar day, computed on read from `scheduled_at` converted to Dhaka time (AC4.2.1 to AC4.2.3). Overdue is a day before the current Dhaka day; Today is the current Dhaka day at any hour; Upcoming is a day after it.

3. When is "today" judged?
   Answer: on each request, from the current Dhaka date. A refresh after midnight Dhaka uses the new day (AC4.2.4).

4. Does a weekend change the grouping?
   Answer: no. The day is the Dhaka date only (AC4.2.5; A6).

5. Who may open the worklist?
   Answer: a salesperson sees only their own list. A manager gets 403, because the manager's view is the team page in U5. Decision taken here from the stories (the team page is U5); the person may change it at review.

6. What is the sort order and the page size?
   Answer: within each group, by `scheduled_at` then `id`; 50 per page; `page` from 1; no page given means page 1; a bad `page` returns 422 naming `page`; a page past the last returns an empty list (AC4.4.1 to AC4.4.5; NFR7). The empty-list choice matches U2 and U3 paging.

7. Can an Overdue follow-up be rescheduled to a past time?
   Answer: no. The past-time rule of U3 (BR3.3) applies: the new time must be in the future at the minute (AC4.1.5).

8. How are Overdue follow-ups completed or cancelled?
   Answer: through the U3 Done and cancel services unchanged (AC4.1.5). The worklist adds no new write path.

9. How are times shown on screen?
   Answer: every time on the worklist is shown in Dhaka time with the label "Dhaka time" (AC4.3.1 to AC4.3.4). Storage stays in UTC (AC4.3.3). The history read (AC4.3.5) is built in U5; U4 only adds the shared display helper it will use.

10. Is the worklist read-only apart from the actions?
    Answer: yes. Opening the worklist writes nothing and records no event.
