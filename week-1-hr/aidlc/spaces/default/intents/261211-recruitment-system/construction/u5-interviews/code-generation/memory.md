<!-- INVARIANT: examples are single-line HTML comments so a fresh template parses to total=0 (MEMORY_EMPTY). Do NOT un-comment or split across lines. t100 guards this. -->
> This file is kept up to date automatically while the stage runs.

## Interpretations
<!-- example: 2026-05-29T10:14:32Z — chose REST over GraphQL; the consuming team only needs CRUD, revisit if subscriptions land -->
- 2026-12-18T10:00:00Z — My interviews loads the list from the API when the page opens, even though the server rendered it, so AC5.5.12's load error can show instead of a blank page.
- 2026-12-18T10:00:00Z — The interviewer list answers `{"results": [...]}` (id and name only), matching the other list bodies; a missing `role` is refused 422 like an unknown one.
- 2026-12-18T10:00:00Z — An inactive user with the interviewer role is refused like a non-interviewer (BR1.3 reads "an interviewer" as one who can sign in).
- 2026-12-18T10:00:00Z — Reschedule takes no `now`: no reschedule rule depends on the clock, and the audit entry holds no time of its own.

## Deviations
<!-- example: 2026-05-29T10:14:32Z — skipped the optional caching layer the stage prose suggested; the dataset is small enough that it adds risk -->
- 2026-12-18T10:00:00Z — Test fixtures went into `app/interviews/tests/conftest.py` rather than `support.py`; support.py keeps the plain helpers.
- 2026-12-18T10:00:00Z — New shared front-end modules (`dialogs.js`, `interview-slot.js`, `staff-list.js`) and template partials (`interviews/slot_fields.html`, `interviews/table.html`, `partials/pager.html`, `partials/list_status.html`, `partials/staff_table.html`, `recruiter/applicants_table.html`), and U4's applicants panel and page refactored onto them, to keep jscpd at 0 clones.
- 2026-12-18T10:00:00Z — Earlier test helpers moved to shared places to avoid clones: `send_together` and `log_lines` into `core/tests/support.py`, and `newApplicant` into `e2e/tests/helpers.ts`.
- 2026-12-18T10:00:00Z — No seed message test existed to extend (step 21), so `test_the_seed_message_names_the_interview_count` is new.
- 2026-12-18T10:00:00Z — U4's `test_br5_1_the_temporary_checks_answer_false_and_zero_until_u5_and_u6` now checks only the offer stubs; the interview checks are real and need the database.

## Tradeoffs
<!-- example: 2026-05-29T10:14:32Z — picked TDD over BDD this run; the team is unit-first and the domain is well-understood -->
- 2026-12-18T10:00:00Z — Clashes are left entirely to the exclusion constraints (no Python pre-check), so a race can never slip past; the price is that a clash is seen only at INSERT/UPDATE and mapped from the constraint name.
- 2026-12-18T10:00:00Z — Shared partials and modules add indirection to U4's applicants page, in exchange for 0 duplicated lines across the three staff lists.
- 2026-12-18T10:00:00Z — The e2e interview tests each book their own hour, because moving a date past a weekend can land two tests on the same day in the one shared database.

## Open questions
<!-- example: 2026-05-29T10:14:32Z — confirm the retention window with compliance before the next stage hardens the schema -->
- 2026-12-18T10:00:00Z — None for U5. U6 replaces `offers.selectors.has_accepted_offer` and `offers.services.withdraw_open_offer` (AC4.6.6 stays open until then).
