# Functional Design Questions: U5 Manager numbers and lead history

BMAD agent: Architect (Winston)
Sources: `stories.md` (US5.1 to US5.4, and the deferred AC4.3.5), `unit-of-work.md` (U5), U3 `rules.md`, U4 `rules.md`, the LeadEvent model (`history/models.py`) and the event writes in `followups/services.py` and `leads/services.py`.

These questions were answered from the record. Each answer states the choice made and where it comes from. The person can change any of them at the review.

1. Who sees the team page and its numbers?
   Answer: only a manager. A salesperson gets 403 (AC5.1.3). Unauthenticated callers get 401.

2. Which salespeople are listed?
   Answer: every account with the salesperson role, ordered by id, paged 50 per page (NFR7). A salesperson with no Overdue or Done follow-ups still appears, with zero (AC5.1.2).

3. What is an Overdue count?
   Answer: the number of that salesperson's PLANNED follow-ups whose Dhaka date is before the current Dhaka date (BR4.2). A Done or Cancelled follow-up never counts (AC5.1.4).

4. What is the weekly Done window?
   Answer: from the most recent Sunday 00:00 Dhaka, up to but not including the following Sunday 00:00 Dhaka. A Wednesday 16 December 2026 gives Sunday 13 December 00:00 to Sunday 20 December 00:00 (AC5.2.1 to AC5.2.3). Every day counts (AC5.2.4).

5. Which time decides the window for a Done follow-up?
   Answer: its completion time (`completed_at`), not its planned time (AC5.2.5). The owner counted is the owner at completion (BR3.14).

6. Are the counts stored?
   Answer: no. They are computed on each read, so they are never stale (BR5.6).

7. Who may read a lead's history?
   Answer: a manager reads any lead's history. A salesperson reads only the history of their own lead; another salesperson's lead gives 404 (AC5.3.5).

8. In what order are entries shown?
   Answer: by occurred time, then id (AC5.3.1). Paged 50 per page; a bad `page` gives 422 naming `page`.

9. What does each entry show?
   Answer: the acting user's name, the time in Dhaka time with the label "Dhaka time" (AC4.3.5, AC5.3.2), and the event's own facts: the owner moved from and to for a reassignment (AC5.3.3); the outcome or reason for a Done or Cancelled follow-up; the old and new time for a reschedule (AC5.3.4).

10. Can a history entry be changed through the application?
    Answer: no. There is no edit or delete route; PUT, PATCH and DELETE on an entry return 405 (AC5.4.1, AC5.4.2).

11. Can the database change a history entry?
    Answer: no. A database trigger refuses UPDATE and DELETE on the lead_event table (AC5.4.3, AC5.4.4).

12. How many entries does an action add?
    Answer: exactly one per action, written in the same transaction as the action (AC5.4.5; BR3.15).

13. Which terminal-row correction is made in U5?
    Answer: the follow-up trigger also refuses changes to `lead_id` and `completed_at` on DONE and CANCELLED rows (correction from the U3 review; BR5.12).

14. What happens to the unlocked read noted in the U3 review?
    Answer: the read in `_lock_and_read` is of `lead_id`, which the trigger in answer 13 now makes immutable after insert. The read is therefore safe without a lock, and the code comment says so (correction; BR5.13).
