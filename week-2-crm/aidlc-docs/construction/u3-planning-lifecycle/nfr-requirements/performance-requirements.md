# Performance Requirements: U3 Follow-up planning and lifecycle

BMAD agent: Architect (Winston)
Sources: `requirements.md` (NFR7.1, NFR9.1), `stories.md` (US3.1 to US3.9), `functional-spec.md` (sections 3 to 6).

## Position

The SRS sets no numeric response-time target. U3 adds none, so no target is invented.

## Requirements for U3

| ID | Requirement | Source | Test |
|---|---|---|---|
| P3.1 | The follow-up list of a lead is paged: at most 50 per page, ordered by scheduled time then id, `page` from 1; a bad `page` returns 422 naming `page`. | NFR7.1; US3.1 | API test with 120 follow-ups: page 1 has 50, page 3 has 20, the same order every request |
| P3.2 | The plan, Done, cancel and reschedule flows can be completed by keyboard alone at 375 px. | NFR9.1; US1.5 | End-to-end run with keyboard input only at 375 px for plan, Done, cancel and reschedule |

## Out of scope for U3

- The worklist paging and views (U4); response-time targets.
