# Performance Design: U4 Worklist and time

BMAD agent: Architect (Winston)
Sources: `performance-requirements.md` (P4.1, P4.2), `logical-components.md`, `functional-spec.md` (sections 3 and 6).

## Design

| Requirement | Design element | How it works |
|---|---|---|
| P4.1 | Worklist service with the shared paging helper | Each of the three groups is one query with a UTC range for its Dhaka day, ordered by scheduled time then id, limit 50 per group; `page` is checked first (below 1 or not a number gives 422 naming `page`). A page past the last gives an empty list. |
| P4.2 | Worklist screen on the U1 layout | Single column at 375 px; each row's controls are native buttons, so keyboard use needs no extra script. |

## Budgets

The SRS sets no response-time target, so none is set here.

Requirement IDs traced here: NFR1.1, NFR2.1, NFR3.1, NFR4.1, NFR5.1, NFR6.1, NFR7.1, NFR8.1, NFR9.1, NFR10.1, NFR11.1 (see logical-components.md for the mapping).
