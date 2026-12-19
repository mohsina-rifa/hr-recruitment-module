# Performance Requirements: U2 Leads and assignment

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR7.1, NFR9.1), `stories.md` (US2.4), `functional-spec.md` (sections 5 and 7), `rules.md` (BR2.14).

## Position

The SRS sets no numeric response-time target. U2 adds none, so no target is invented.

## Requirements for U2

| ID | Requirement | Source | Test |
|---|---|---|---|
| P2.1 | The lead list is paged: at most 50 leads per page, ordered by id, `page` starting at 1. A page past the last returns an empty list; a bad `page` returns 422 naming `page`. | NFR7.1; BR2.14; AC2.4.4, AC2.4.5 | API test with 120 leads: page 1 has 50, page 3 has 20, the order is the same on every request |
| P2.2 | The lead create form, lead list and lead detail are readable and usable at 375 px wide, and show the owner's name. | NFR9.1; US1.5; AC2.1.5 | Screen check at 375 px in the end-to-end run |

## Out of scope for U2

- Response-time targets, and paging of the worklist and history (U4 and U5).
