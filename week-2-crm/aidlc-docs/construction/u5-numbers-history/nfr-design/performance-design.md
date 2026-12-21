# Performance Design: U5 Manager numbers and lead history

BMAD agent: Architect (Winston)
Sources: `performance-requirements.md` (P5.1, P5.2, P5.3), `logical-components.md`, `functional-spec.md` (sections 3 to 6, 9).

## Design

| Requirement | Design element | How it works |
|---|---|---|
| P5.1 | Team service with the shared paging helper | The salesperson list is one query in id order with offset and limit 50; `page` is checked first (below 1 or not a number gives 422 naming `page`). |
| P5.2 | History service with the shared paging helper | One query per page on the lead's events in occurred-time then id order, limit 50. |
| P5.3 | Team page and history screen on the U1 layout | Single column at 375 px; controls are native buttons, so keyboard use needs no extra script. |

Requirement IDs traced here: NFR1.1, NFR2.1, NFR3.1, NFR4.1, NFR5.1, NFR6.1, NFR7.1, NFR8.1, NFR9.1, NFR10.1, NFR11.1 (mapping in logical-components.md).
