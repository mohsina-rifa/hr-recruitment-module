# Scalability Design: U4 Worklist and time

BMAD agent: Architect (Winston)
Sources: `scalability-requirements.md` (SC4.1, NFR1.1), `logical-components.md`.

## Design

| Requirement | Design element | How it works |
|---|---|---|
| SC4.1 | Bounded group queries | Each group loads at most 50 rows; the Dhaka day is a UTC range in the query, so the database filters by day and no full-table load happens. |
| NFR1.1 | Read only | The worklist takes no lock; Done, Cancel and Reschedule reuse the U3 locks (BR3.12). |

## Scaling approach

One application and one database, as Compose defines them (C1). No horizontal scaling, queue or cache is designed.

Requirement IDs traced here: NFR1.1, NFR2.1, NFR3.1, NFR4.1, NFR5.1, NFR6.1, NFR7.1, NFR8.1, NFR9.1, NFR10.1, NFR11.1 (see logical-components.md for the mapping).
