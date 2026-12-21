# Performance Requirements: U5 Manager numbers and lead history

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR7.1, NFR9.1), `stories.md` (US5.1 to US5.4), `functional-spec.md` (sections 2, 5, 6, 9).
Requirement IDs traced here: NFR7.1, NFR9.1.

## Position

The SRS sets no numeric response-time target. U5 adds none.

## Requirements for U5

| ID | Requirement | Source | Test |
|---|---|---|---|
| P5.1 | The team list is paged 50 per page in id order; `page` below 1 or not a number gives 422 naming `page`; a page past the last gives an empty list (NFR7.1; BR5.2). | NFR7.1 | API test with 120 salespeople: page 1 has 50, page 3 has 20; bad page 422 |
| P5.2 | The history list is paged 50 per page in occurred-time then id order (NFR7.1; BR5.8). | NFR7.1 | API test with 120 events: page 1 has 50, page 3 has 20, the same order each time |
| P5.3 | The team page and the history screen work at 375 px and by keyboard alone, one column (NFR9.1). | NFR9.1 | End-to-end run with keyboard input only at 375 px |

## Out of scope for U5

- Response-time targets (none in the SRS); caching of counts (BR5.6 computes them on read).
