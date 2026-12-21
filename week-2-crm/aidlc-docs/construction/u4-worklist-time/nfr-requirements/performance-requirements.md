# Performance Requirements: U4 Worklist and time

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR7.1, NFR9.1), `stories.md` (US4.1 to US4.4), `functional-spec.md` (sections 2 to 6).

## Position

The SRS sets no numeric response-time target. U4 adds none.

## Requirements for U4

| ID | Requirement | Source | Test |
|---|---|---|---|
| P4.1 | Each worklist group (Overdue, Today, Upcoming) is paged: 50 per page, `page` from 1, sorted by scheduled time then id. A bad `page` returns 422 naming `page`; a page past the last returns an empty list. | NFR7.1; US4.4; BR4.5, BR4.6 | API test with 120 Overdue rows: page 1 has 50, page 3 has 20; same order on each request; bad page 422 |
| P4.2 | The worklist and its Done, Cancel and Reschedule controls work at 375 px and by keyboard alone, one column. | NFR9.1; US4.1 | End-to-end run with keyboard input only at 375 px |

## Out of scope for U4

- Response-time targets (none in the SRS); caching of worklist lists.
