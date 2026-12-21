# Scalability Design: U5 Manager numbers and lead history

BMAD agent: Architect (Winston)
Sources: `scalability-requirements.md` (SC5.1, SC5.2), `logical-components.md`.

## Design

| Requirement | Design element | How it works |
|---|---|---|
| SC5.1 | Team counts on read | One Overdue count and one Done count per salesperson on the page; the number of queries per page is fixed. |
| SC5.2 | One insert per action | A history write is one insert in the action's transaction; U5 adds no lock. The unlocked read of `lead_id` is safe (BR5.13). |

## Scaling approach

One application and one database, as Compose defines them (C1). No horizontal scaling, queue or cache is designed.

Requirement IDs traced here: NFR1.1, NFR2.1, NFR3.1, NFR4.1, NFR5.1, NFR6.1, NFR7.1, NFR8.1, NFR9.1, NFR10.1, NFR11.1 (mapping in logical-components.md).
